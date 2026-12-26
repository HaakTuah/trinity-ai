// Trinity v0.2.2 guest ABI and call path are pinned in docs/hook.md.
#ifndef OBSERVER_FIXTURE
extern const volatile signed char GwSystem[];
extern const volatile signed char GwPlayer[][0x38];
extern unsigned __osRdbSend(unsigned char *bytes, unsigned count, unsigned type);

// RecompModTool replaces calls to this import with a runtime export.
// The volatile read keeps the compiler from folding the dummy call.
__attribute__((section(".recomp_import.*"), noinline, used))
int recomphook_get_return_s32(void) {
    static volatile int placeholder;
    return placeholder;
}
#endif

#define RECOMP_HOOK(name) __attribute__((section(".recomp_hook." #name), used))
#define RECOMP_HOOK_RETURN(name) __attribute__((section(".recomp_hook_return." #name), used))

enum { BOARD = 1, TURNS = 2, TURN = 3, SEAT = 0x0F, BOARD_TAG = 0x3E + 17 };
enum { STAT = 4, CHAIN = 0x0F, SPACE = 0x10, NEXT_CHAIN = 0x11, NEXT_SPACE = 0x12 };

typedef struct {
    int seat, turn, total, chain, space;
} Turn;

static struct {
    enum { IDLE, OPENED, ONE_ARROW, TWO_ARROWS, SELECTED } phase;
    unsigned char depth;
    Turn start;
    int arrow;
} fork_event;

static int read_turn(Turn *t) {
    // Board zero alone would also admit MP1 and MP2 guests.
    if (GwSystem[BOARD] != 0 || (unsigned char)GwSystem[BOARD_TAG] != 0x80) return 0;
    t->seat = GwSystem[SEAT];
    if (t->seat < 0 || t->seat >= 4) return 0;
    const volatile signed char *player = GwPlayer[t->seat];
    if (!(player[STAT] & 1)) return 0;
    t->turn = GwSystem[TURN];
    t->total = GwSystem[TURNS];
    t->chain = player[CHAIN];
    t->space = player[SPACE];
    return t->turn > 0 && t->turn <= t->total && t->chain >= 0 && t->space >= 0;
}

static int same_turn(void) {
    Turn now;
    const Turn *start = &fork_event.start;
    return read_turn(&now) && now.seat == start->seat && now.turn == start->turn
        && now.total == start->total && now.chain == start->chain && now.space == start->space;
}

// One fixed-length ASCII record. No game formatter, strings or file paths.
static void report(int chain, int space) {
    const Turn *t = &fork_event.start;
    static const char format[] =
        "[trinity-ai] Chilly Waters turn=### P# CPU arrow=# from=###/### next=###/###\n";
    unsigned char line[sizeof format - 1];
    unsigned values[] = {t->turn, t->seat + 1, fork_event.arrow, t->chain, t->space, chain, space};
    unsigned field = sizeof values / sizeof *values;
    unsigned value = 0;
    for (unsigned i = sizeof line; i-- > 0;) {
        if (format[i] == '#') {
            if (format[i + 1] != '#') value = values[--field];
            line[i] = (unsigned char)('0' + value % 10);
            value /= 10;
        } else {
            line[i] = (unsigned char)format[i];
        }
    }
    __osRdbSend(line, sizeof line, 1);
}

// Ignore all three pointer arguments. Nothing from the overlay is retained.
// Count even unsupported entries. No overlapping call can start a new event
// until all have returned. At saturation the true depth is no longer known.
enum { SATURATED = 255 };
RECOMP_HOOK(MB1Ev_BranchMain)
void branch_start(void) {
    if (fork_event.depth < SATURATED) ++fork_event.depth;
    if (fork_event.depth != 1 || !read_turn(&fork_event.start)) {
        fork_event.phase = IDLE;
        return;
    }
    fork_event.phase = OPENED;
}

// The stock constructor appends one arrow per nonnegative space ID.
RECOMP_HOOK_RETURN(func_800D6D2C_shared_board)
void arrow_added(void) {
    if ((fork_event.phase != OPENED && fork_event.phase != ONE_ARROW) || !same_turn()) {
        fork_event.phase = IDLE;
        return;
    }
    fork_event.phase = fork_event.phase == OPENED ? ONE_ARROW : TWO_ARROWS;
}

RECOMP_HOOK_RETURN(func_800D7518_shared_board)
void arrow_selected(void) {
    if (fork_event.phase != TWO_ARROWS || !same_turn()) {
        fork_event.phase = IDLE;
        return;
    }
    int selected = recomphook_get_return_s32();
    if (selected != 0 && selected != 1) {
        fork_event.phase = IDLE;
        return;
    }
    fork_event.arrow = selected + 1;
    fork_event.phase = SELECTED;
}

RECOMP_HOOK_RETURN(MB1Ev_BranchMain)
void branch_end(void) {
    if (!fork_event.depth || fork_event.depth == SATURATED) return;
    --fork_event.depth;
    int complete = fork_event.phase == SELECTED;
    fork_event.phase = IDLE;
    if (!complete || !same_turn()) return;
    const volatile signed char *player = GwPlayer[fork_event.start.seat];
    int chain = player[NEXT_CHAIN];
    int space = player[NEXT_SPACE];
    if (chain < 0 || space < 0) return;
    if (chain == fork_event.start.chain && space == fork_event.start.space) return;
    report(chain, space);
}
