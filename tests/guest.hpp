// #10 makes early return hooks detectable through visible MIPS delay-slot effects.
// All guest functions below are original small fixtures. Addresses serve only
// to bind the package's hooks to their stand-ins. No game code is present.
using U = uint32_t;
constexpr U OUTER = 0x80116484, ADD = 0x800D6D2C, SELECT = 0x800D7518;
constexpr U COUNTERS = 0xA000;
static U i(U op, U s, U t, int n) { return (op<<26)|(s<<21)|(t<<16)|uint16_t(n); }
static U jal(U addr) { return 0x0c000000|((addr>>2)&0x3ffffff); }
static constexpr U jr = 0x03e00008;
static U plus(U t, U s, int n) { return i(9, s, t, n); }
static U load(U t, U s, int n) { return i(35, s, t, n); }
static U store(U t, U s, int n) { return i(43, s, t, n); }
static U byte_store(U t, U s, int n) { return i(40, s, t, n); }

// a0 points at a synthetic player, a1 at three counters, a2 carries
// the choice, a3 the number of arrows, t7 the nesting mode.
// The add routine increments a counter in its return delay slot.
// The selector deposits its result in v0 only in its return delay slot.
static const std::vector<U> add_code{
    load(8, 5, 0), 0, plus(8, 8, 1), jr, store(8, 5, 0)
};
static const std::vector<U> select_code{
    load(8, 5, 4), 0, plus(8, 8, 1), store(8, 5, 4), jr, plus(2, 6, 0)
};

static std::vector<U> outer_code() {
    std::vector<U> w;
    auto emit = [&](U word) { w.push_back(word); };
    auto jump_if_zero = [&](U reg) {
        size_t branch = w.size();
        emit(i(4, reg, 0, 0));
        emit(0);
        return branch;
    };
    auto here = [&](size_t p) { w[p] |= U(w.size() - p - 1); };
    emit(plus(29, 29, -32)); emit(store(31, 29, 28)); emit(store(15, 29, 24));
    emit(load(8, 5, 8)); emit(0); emit(plus(8, 8, 1)); emit(store(8, 5, 8));
    // Mode 2 nests two more calls. Mode 3 makes two siblings.
    auto leaf = jump_if_zero(15);
    emit(plus(14, 15, -3));
    auto siblings = jump_if_zero(14);
    emit(jal(OUTER)); emit(plus(15, 15, -1));
    auto exit_chain = jump_if_zero(0);
    here(siblings);
    emit(jal(OUTER)); emit(plus(15, 0, 0));
    emit(jal(OUTER)); emit(plus(15, 0, 0));
    auto exit_siblings = jump_if_zero(0);
    here(leaf);
    emit(jal(ADD)); emit(0);
    emit(plus(8, 7, -1));
    auto one = jump_if_zero(8);
    emit(jal(ADD)); emit(0);
    emit(plus(8, 7, -2));
    auto two = jump_if_zero(8);
    emit(jal(ADD)); emit(0);
    here(one); here(two);
    emit(jal(SELECT)); emit(plus(2, 0, 45)); // Distinct pre-selector poison.
    emit(plus(8, 0, 15));
    emit((8u<<21)|(2u<<16)|(8u<<11)|0x23); // subu t0, t0, v0
    emit(byte_store(8, 4, 0x11));
    emit(plus(9, 2, 2));
    here(exit_chain); here(exit_siblings);
    emit(load(15, 29, 24)); emit(load(31, 29, 28)); emit(plus(29, 29, 32));
    emit(jr); emit(byte_store(9, 4, 0x12)); // End hook must see the final byte.
    return w;
}
