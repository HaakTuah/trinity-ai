// #10 verifies that injected hooks preserve the guest turn and report only supported choices.
// The driver extracts pinned runtime definitions into its private build tree.
// Supply just the declarations needed for one native observer.
#include <memory>
#include <unistd.h>
#include <variant>
using u32 = uint32_t;
namespace recomp::mods {
using GenericFunction = std::variant<recomp_func_t*>;
void setup_hooks(size_t);
void set_hook_type(size_t, bool);
void register_hook(size_t, size_t, GenericFunction);
void run_hook(uint8_t*, recomp_context*, size_t);
}
namespace ultramodern::error_handling {
void message_box(const char*) { abort(); }
}
#define ULTRAMODERN_QUICK_EXIT() abort()
#include <runtime.inc>
#undef ULTRAMODERN_QUICK_EXIT

namespace automatic {
#include "guest.hpp"
static std::unordered_map<U, size_t> index;
static std::vector<recomp_func_t*> active;
// E starts an outer call, A adds an arrow, S selects and F finishes.
static std::string roles, jumps, dispatches;

static recomp_func_t *lookup(int32_t address) {
    jumps += U(address) == ADD ? 'A' : U(address) == SELECT ? 'S' : 'E';
    return active.at(index.at(address));
}

// Only the generated code calls this function. Check timing at each slot,
// including the selector's return delay slot and the last destination write.
static void dispatch(uint8_t *rdram, recomp_context *ctx, size_t slot) {
    char role = roles.at(slot);
    dispatches += role;
    auto count = std::count(dispatches.begin(), dispatches.end(), role);
    if (role == 'E') assert(MEM_W(8, ctx->r5) == count - 1);
    if (role == 'A') assert(MEM_W(0, ctx->r5) == count);
    if (role == 'S') assert(ctx->r2 == ctx->r6);
    if (role == 'F') {
        assert(MEM_BU(0x11, ctx->r4) == 15 - int32_t(ctx->r6));
        assert(MEM_BU(0x12, ctx->r4) == 2 + int32_t(ctx->r6));
    }
    recomp_context before;
    memcpy(&before, ctx, sizeof before);
    long mark = ftell(stdout);
    assert(!mprotect(rdram, GAME, PROT_READ));
    recomp::mods::run_hook(rdram, ctx, slot);
    assert(!mprotect(rdram, GAME, PROT_READ | PROT_WRITE));
    assert(!memcmp(ctx, &before, sizeof before) && hook_contexts.size() == 1);
    if (role != 'F') assert(ftell(stdout) == mark);
}

static void compare(uint8_t *rdram, int base, const LiveGeneratorOutput &plain,
                    const LiveGeneratorOutput &hooked, Trial t) {
    int nest = t.overlap == TRIPLE ? 2 : t.overlap == SIBLINGS ? 3 : 0;
    std::string leaf = std::string(t.arrows, 'A') + "S";
    auto calls = nest == 2 ? "EE"+leaf : nest == 3 ? "E"+leaf+"E"+leaf : leaf;
    auto hooks = nest == 2 ? "EEE"+leaf+"FFF" : nest == 3 ? "EE"+leaf+"FE"+leaf+"FF" : "E"+leaf+"F";
    int player = PLAYERS + 0x38 * t.seat;
    constexpr gpr kseg = 0xffffffff80000000ull;
    std::vector<uint8_t> game(GAME);
    recomp_context control;
    for (bool enabled : {false, true}) {
        assert(!mprotect(rdram + base, 4096, enabled ? PROT_READ | PROT_WRITE : PROT_NONE));
        memset(rdram, 0, GAME);
        memset(rdram + STACK - 4096, 0xcc, 4096);
        prepare(rdram, t);
        active = (enabled ? hooked : plain).functions;
        jumps.clear();
        dispatches.clear();
        recomp_context ctx;
        memset(&ctx, 0x42, sizeof ctx);
        ctx.r0 = 0;
        ctx.r29 = kseg + STACK;
        ctx.f_odd = nullptr;
        ctx.mips3_float_mode = 0;
        ctx.r4 = kseg + player;
        ctx.r5 = kseg + COUNTERS;
        ctx.r6 = (gpr)(int64_t)t.pick;
        ctx.r7 = t.arrows;
        ctx.r15 = nest;
        long mark = ftell(stdout);
        active.at(index.at(OUTER))(rdram, &ctx);
        assert(jumps == calls);
        assert(dispatches == (enabled ? hooks : ""));
        assert(ctx.r2 == ctx.r6 && ctx.r29 == kseg + STACK);
        auto want = enabled ? record(t) : "";
        assert(mark >= 0 && !fflush(stdout) && ftell(stdout) == mark + long(want.size()));
        std::string actual(want.size(), ' ');
        assert(pread(fileno(stdout), actual.data(), actual.size(), mark) == ssize_t(want.size()));
        assert(actual == want);
        if (!enabled) {
            int leaves = nest == 3 ? 2 : 1;
            int32_t counters[] = {t.arrows * leaves, leaves, nest ? 3 : 1};
            assert(!memcmp(rdram + COUNTERS, counters, sizeof counters));
            uint32_t seed = 0x10203040 + t.seat;
            assert(!memcmp(rdram + SEED, &seed, sizeof seed));
            assert(BYTE(player + 0x11) == 15 - t.pick && BYTE(player + 0x12) == 2 + t.pick);
            memcpy(game.data(), rdram, GAME);
            memcpy(&control, &ctx, sizeof ctx);
        } else {
            assert(!memcmp(game.data(), rdram, GAME));
            assert(!memcmp(&control, &ctx, sizeof ctx));
        }
    }
}

static void run(uint8_t *rdram, const Context &mod, LiveGeneratorOutput &native,
                const std::vector<uint8_t> &code, int32_t &addr) {
    native.set_reference_symbol_jump(0, __osRdbSend_recomp);
    native.populate_import_symbol_jumps(0, recomphook_get_return_s32);
    Context guest;
    guest.use_lookup_for_all_function_calls = true;
    guest.sections.resize(1);
    auto install = [&](U vram, std::vector<U> words) {
        size_t id = guest.functions.size();
        assert(index.emplace(vram, id).second);
        for (auto &word : words) word = __builtin_bswap32(word);
        guest.functions.emplace_back(vram, 0, words, "fixture" + std::to_string(id), 0);
    };
    install(ADD, add_code);
    install(SELECT, select_code);
    install(OUTER, outer_code());
    LiveGeneratorInputs in{};
    in.get_function = lookup;
    in.run_hook = dispatch;
    auto plain = compile(guest, in);
    // The four bindings were validated by overlay, address and type in main.
    // Only this synthetic slot table stands in for loader registration.
    recomp::mods::setup_hooks(mod.hooks.size());
    for (const auto &hook : mod.hooks) {
        size_t slot = roles.size();
        bool end = hook.flags == HookFlags::AtReturn;
        auto &slots = end ? in.return_func_hooks : in.entry_func_hooks;
        assert(slots.emplace(index.at(hook.original_vram), slot).second);
        recomp::mods::set_hook_type(slot, end);
        recomp::mods::register_hook(slot, 0, native.functions.at(hook.func_index));
        roles += hook.original_vram == OUTER ? (end ? 'F' : 'E') : hook.original_vram == ADD ? 'A' : 'S';
    }
    auto hooked = compile(guest, in);
    for (int base : bases) {
        addr = load_mod(rdram, base, code);
        for (auto t : turns) compare(rdram, base, plain, hooked, t);
        for (size_t i = 0; i < code.size(); ++i) assert(BYTE(base + i) == code[i]);
        assert(!mprotect(rdram + base, 4096, PROT_NONE));
        printf("Automatic hooks at %08x passed %zu paired synthetic turns.\n", unsigned(addr), std::size(turns));
    }
}
} // namespace automatic
