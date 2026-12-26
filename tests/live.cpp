// Exercise our packaged callbacks directly and through invented MIPS functions.
#ifdef NDEBUG
#error "LiveRecomp test requires assertions"
#endif
#include <bit>
#include <cassert>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <set>
#include <sstream>
#include <sys/mman.h>
#include "recompiler/live_recompiler.h"

using namespace N64Recomp;
static_assert(sizeof(void*) == 8 && std::endian::native == std::endian::little);
constexpr int RAM = 32 << 20, GAME = 8 << 20, STACK = 12 << 20;
constexpr int SYS = 0xCD058, PLAYERS = 0xD1108, SEED = 0x97650;
static recomp_func_t *start, *add_arrow, *select_arrow, *finish;
static recomp_context saved;
static int calls, logs;
static char output[100];

// Model just the two runtime boundaries. The hook reads the preserved v0.
static void selector(uint8_t*, recomp_context *ctx) {
    ++calls;
    ctx->r2 = (gpr)(int32_t)saved.r2;
}

static void debug(uint8_t *rdram, recomp_context *ctx) {
    assert(ctx->r5 < sizeof output && ctx->r6 == 1);
    for (unsigned i = 0; i < ctx->r5; ++i) output[i] = MEM_B(i, ctx->r4);
    output[ctx->r5] = 0;
    ctx->r2 = ctx->r5;
    ++logs;
}

static void invoke(recomp_func_t *function, uint8_t *rdram, int result = 45) {
    recomp_context ctx{};
    ctx.r29 = 0xffffffff80000000ull + STACK;
    ctx.r2 = (gpr)(int64_t)result;
    saved = ctx;
    function(rdram, &ctx);
    assert(ctx.r29 == saved.r29);
}

// N64ModernRuntime swaps bytes inside each word. Keep game RAM read-only
// throughout every hook, including the debug call and the duplicate return.
#define BYTE(offset) rdram[(offset) ^ 3]
enum Overlap { NONE, TRIPLE, SIBLINGS };
struct Trial {
    int seat, pick, arrows, cpu, board, tag, expected;
    Overlap overlap = NONE;
};

// Each overlap is followed by a supported turn to check recovery.
static constexpr Trial turns[] = {
    {0, 0, 2, 1, 0, 128, 0, TRIPLE}, {0, 0, 2, 1, 0, 128, 1},
    {0, 0, 2, 1, 0, 128, 0, SIBLINGS}, {0, 1, 2, 1, 0, 128, 1},
    {1, 0, 2, 1, 0, 128, 1}, {1, 1, 2, 1, 0, 128, 1},
    {2, 0, 2, 1, 0, 128, 1}, {2, 1, 2, 1, 0, 128, 1},
    {3, 0, 2, 1, 0, 128, 1}, {3, 1, 2, 1, 0, 128, 1},
    {0, 0, 2, 0, 0, 128, 0}, {0, 0, 2, 1, 1, 128, 0},
    {0, 0, 1, 1, 0, 128, 0}, {0, 0, 3, 1, 0, 128, 0},
    {0, -1, 2, 1, 0, 128, 0}, {0, 2, 2, 1, 0, 128, 0},
    {0, 0, 2, 1, 0, 129, 0}, {0, 0, 2, 1, 0, 0, 0},
};

static std::string record(Trial t) {
    if (!t.expected) return {};
    char want[128];
    snprintf(want, sizeof want, "[trinity-ai] Chilly Waters turn=003 P%d CPU arrow=%d from=010/007 next=%03d/%03d\n",
             t.seat + 1, t.pick + 1, 15 - t.pick, t.pick + 2);
    return want;
}

static void prepare(uint8_t *rdram, Trial t) {
    size_t player = PLAYERS + 0x38 * t.seat;
    BYTE(SYS + 1) = t.board;
    BYTE(SYS + 2) = 20;
    BYTE(SYS + 3) = 3;
    BYTE(SYS + 0xF) = t.seat;
    BYTE(SYS + 0x4F) = t.tag;
    BYTE(player + 4) = t.cpu;
    BYTE(player + 0xF) = 10;
    BYTE(player + 0x10) = 7;
    BYTE(player + 0x11) = 60;
    BYTE(player + 0x12) = 41;
    uint32_t seed = 0x10203040 + t.seat;
    memcpy(rdram + SEED, &seed, 4);
}

static void trial(uint8_t *rdram, Trial t) {
    auto [seat, pick, arrows, cpu, board, tag, expected, overlap] = t;
    calls = logs = 0;
    size_t player = PLAYERS + 0x38 * seat;
    uint32_t seed = 0x10203040 + seat;
    prepare(rdram, t);
    assert(!mprotect(rdram, GAME, PROT_READ));
    invoke(start, rdram);
    if (overlap != NONE) {
        invoke(start, rdram);
        if (overlap == SIBLINGS) invoke(finish, rdram);
        invoke(start, rdram);
    }
    for (int i = 0; i < arrows; ++i) invoke(add_arrow, rdram);
    invoke(select_arrow, rdram, pick);
    assert(logs == 0);
    // Mimic the setter after selection with a new scheduled exit.
    assert(!mprotect(rdram, GAME, PROT_READ | PROT_WRITE));
    BYTE(player + 0x11) = 15 - pick;
    BYTE(player + 0x12) = pick + 2;
    assert(!mprotect(rdram, GAME, PROT_READ));
    invoke(finish, rdram);
    assert(logs == expected);
    if (overlap == TRIPLE) invoke(finish, rdram);
    if (overlap != NONE) invoke(finish, rdram);
    invoke(finish, rdram);
    assert(!memcmp(rdram + SEED, &seed, 4));
    assert(!mprotect(rdram, GAME, PROT_READ | PROT_WRITE));
    assert(calls == (overlap == NONE && board == 0 && cpu && arrows == 2 && tag == 0x80));
    assert(logs == expected);
    if (expected) {
        assert(record(t) == output);
        fputs(output, stdout);
    }
}

static std::vector<uint8_t> read_bytes(const char *path) {
    std::ifstream in(path, std::ios::binary);
    assert(in.good());
    return {std::istreambuf_iterator<char>(in), {}};
}

static LiveGeneratorOutput compile(Context &context, LiveGeneratorInputs &inputs) {
    LiveGenerator gen(context.functions.size(), inputs);
    std::ostringstream dummy;
    std::vector<std::vector<uint32_t>> refs;
    for (size_t i = 0; i < context.functions.size(); ++i)
        assert(recompile_function_live(gen, context, i, dummy, refs, true));
    auto native = gen.finish();
    assert(native.good && native.functions.size() == context.functions.size());
    return native;
}

constexpr int bases[] = {16 << 20, 18 << 20};
static int32_t load_mod(uint8_t *rdram, int base, const std::vector<uint8_t> &code) {
    assert(!mprotect(rdram + base, 4096, PROT_READ | PROT_WRITE));
    memset(rdram + base, 0, 4096);
    for (size_t i = 0; i < code.size(); ++i) BYTE(base + i) = code[i];
    return (int32_t)(0x80000000u + base);
}

#include "automatic.hpp"

int main(int argc, char **argv) {
    assert(argc == 2);
    live_recompiler_init();
    const auto syms = read_bytes("mod_syms.bin"), code = read_bytes("mod_binary.bin");
    Context reference, mod;
    assert(Context::from_symbol_file(argv[1], {}, reference, false));
    std::unordered_map<uint32_t, uint16_t> by_rom;
    std::vector<int32_t> reference_vram;
    for (size_t i = 0; i < reference.sections.size(); ++i) {
        by_rom[reference.sections[i].rom_addr] = i;
        reference_vram.push_back(reference.sections[i].ram_addr);
    }
    assert(parse_mod_symbols({(const char*)syms.data(), syms.size()}, code, by_rom, mod) == ModSymbolsError::Good);
    // As in the runtime, defer jump resolution until native code exists.
    mod.set_all_reference_sections_relocatable();
    mod.skip_validating_reference_symbols = true;
    assert(mod.replacements.empty() && mod.sections.size() == 1 && mod.hooks.size() == 4);
    const auto &section = mod.sections[0];
    assert(!section.fixed_address && section.rom_addr == 0 && section.size == code.size());
    for (const auto &rel : section.relocs) assert(rel.type != RelocType::R_MIPS_32);
    int32_t addr = 0;
    LiveGeneratorInputs inputs{};
    inputs.reference_section_addresses = reference_vram.data();
    inputs.local_section_addresses = &addr;
    auto native = compile(mod, inputs);
    assert(native.num_reference_symbol_jumps() == 1);
    const auto jump = native.get_reference_symbol_jump_details(0);
    const auto &target = reference.functions.at(reference.functions_by_name.at("__osRdbSend"));
    assert(target.section_index == jump.section && target.vram == uint32_t(reference_vram.at(jump.section)) + jump.section_offset);
    native.set_reference_symbol_jump(0, debug);
    assert(mod.import_symbols.size() == 1 && mod.import_symbols[0].base.name == "recomphook_get_return_s32");
    assert(mod.import_symbols[0].dependency_index == mod.dependencies_by_name.at("*"));
    native.populate_import_symbol_jumps(0, selector);
    std::set<uint32_t> used;
    auto resolve = [&](const char *name, uint32_t rom, uint32_t vram, HookFlags flags) {
        const auto &orig = reference.functions.at(reference.functions_by_name.at(name));
        assert(orig.section_index == by_rom.at(rom) && orig.vram == vram);
        for (const auto &hook : mod.hooks) {
            if (hook.original_section_vrom == rom && hook.original_vram == vram && hook.flags == flags) {
                assert(used.insert(hook.func_index).second);
                return native.functions.at(hook.func_index);
            }
        }
        abort();
    };
    start = resolve("MB1Ev_BranchMain", 0x31B510, 0x80116484, {});
    finish = resolve("MB1Ev_BranchMain", 0x31B510, 0x80116484, HookFlags::AtReturn);
    add_arrow = resolve("func_800D6D2C_shared_board", 0xEA790, 0x800D6D2C, HookFlags::AtReturn);
    select_arrow = resolve("func_800D7518_shared_board", 0xEA790, 0x800D7518, HookFlags::AtReturn);
    printf("LiveRecomp resolved 4 hooks, %zu relocations, 1 import and 1 debug call.\n", section.relocs.size());

    auto *rdram = (uint8_t*)mmap(nullptr, RAM, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    assert(rdram != MAP_FAILED);
    assert(!mprotect(rdram, GAME, PROT_READ | PROT_WRITE));
    assert(!mprotect(rdram + STACK - 4096, 4096, PROT_READ | PROT_WRITE));
    assert(code.size() + section.bss_size < 4096);
    for (int base : bases) {
        addr = load_mod(rdram, base, code);
        for (auto t : turns) trial(rdram, t);
        assert(!mprotect(rdram + base, 4096, PROT_NONE));
        printf("Base %08x passed 8 CPU choices and 10 negative controls with protected game RAM.\n", unsigned(addr));
    }
    automatic::run(rdram, mod, native, code, addr);
    munmap(rdram, RAM);
}
