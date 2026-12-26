// Only a completed two-way CPU choice in the same Chilly Waters turn may print.
#include <limits.h>
#include <stdio.h>
#include <string.h>

// Byte fixtures use literal offsets independently of the production reader.
// Give the fifth seat no storage so a premature read also fails under ASan.
static signed char system_bytes[0xA4];
static signed char players[4][0x38];
static int selection, reads, writes;
static unsigned char output[100];
static unsigned bytes, kind;

static int recomphook_get_return_s32(void) {
    ++reads;
    return selection;
}

static unsigned __osRdbSend(unsigned char *buf, unsigned size, unsigned type) {
    ++writes;
    bytes = size;
    kind = type;
    if (size < sizeof output) {
        memcpy(output, buf, size);
        output[size] = 0;
    }
    return size;
}

#define OBSERVER_FIXTURE
#define GwSystem ((const volatile signed char *)system_bytes)
#define GwPlayer ((const volatile signed char (*)[0x38])players)
#include "../src/observer.c"

static int passed, failed;

static void check(int ok, const char *what, int line) {
    if (ok) {
        ++passed;
    } else {
        ++failed;
        fprintf(stderr, "tests/observer.c:%d failed %s\n", line, what);
    }
}

#define CHECK(x) check((x), #x, __LINE__)

static void setup(void) {
    memset(system_bytes, 0, sizeof system_bytes);
    memset(players, 0, sizeof players);
    system_bytes[2] = 20;
    system_bytes[3] = 3;
    system_bytes[0xF] = 1;
    system_bytes[0x4F] = -128;
    players[1][4] = 5;
    players[1][0xF] = 1;
    players[1][0x10] = 2;
    players[1][0x11] = 8;
    players[1][0x12] = 9;
    writes = reads = 0;
    selection = 1;
}

static void open_fork(void) {
    branch_start();
    arrow_added();
    arrow_added();
}

static void cycle(void) {
    open_fork();
    arrow_selected();
    branch_end();
}

static void check_report(const char *expected) {
    CHECK(reads == 1);
    CHECK(writes == 1 && kind == 1);
    CHECK(bytes == strlen(expected) && memcmp(output, expected, bytes) == 0);
}

static void all_seats_and_exits(void) {
    for (int seat = 0; seat < 4; ++seat) {
        for (int arrow = 0; arrow < 2; ++arrow) {
            setup();
            memset(players, 0, sizeof players);
            system_bytes[0xF] = (signed char)seat;
            players[seat][4] = 1;
            players[seat][0xF] = 10;
            players[seat][0x10] = 7;
            players[seat][0x11] = (signed char)(15 - arrow);
            players[seat][0x12] = (signed char)(arrow + 2);
            selection = arrow;
            cycle();
            char expected[128];
            snprintf(expected, sizeof expected,
                     "[trinity-ai] Chilly Waters turn=003 P%d CPU arrow=%d from=010/007 next=%03d/%03d\n",
                     seat + 1, arrow + 1, 15 - arrow, arrow + 2);
            check_report(expected);
        }
    }
}

static void completed_choice(void) {
    signed char saved_system[sizeof system_bytes], saved_players[sizeof players];
    setup();
    memcpy(saved_system, system_bytes, sizeof saved_system);
    memcpy(saved_players, players, sizeof saved_players);
    open_fork();
    arrow_selected();
    CHECK(writes == 0);
    CHECK(memcmp(saved_players, players, sizeof players) == 0);
    // Simulate the stock setter *after* the selector, before the outer return.
    players[1][0x11] = 5;
    players[1][0x12] = 0;
    memcpy(saved_players, players, sizeof saved_players);
    branch_end();
    check_report("[trinity-ai] Chilly Waters turn=003 P2 CPU arrow=2 from=001/002 next=005/000\n");
    CHECK(memcmp(saved_system, system_bytes, sizeof system_bytes) == 0);
    CHECK(memcmp(saved_players, players, sizeof players) == 0);

    selection = 0;
    system_bytes[2] = system_bytes[3] = 127;
    system_bytes[0xF] = 3;
    players[3][4] = 1;
    players[3][0xF] = players[3][0x12] = 127;
    reads = writes = 0;
    cycle();
    check_report("[trinity-ai] Chilly Waters turn=127 P4 CPU arrow=1 from=127/000 next=000/127\n");
}

static void reject_invalid_state(void) {
    // Chilly's overlay and board number are reused by the guest boards.
    for (int tag = -127; tag <= 127; ++tag) {
        setup();
        system_bytes[0x4F] = (signed char)tag;
        cycle();
        CHECK(!reads && !writes);
    }
    static const struct { int offset, value; } invalid[] = {
        {1, 1}, {1, -1}, {2, 0}, {3, 0}, {3, -1}, {3, 21},
        {0xF, -1}, {0xF, -128}, {0xF, 4}, {0xF, 127}
    };
    for (unsigned i = 0; i < sizeof invalid / sizeof *invalid; ++i) {
        setup();
        system_bytes[invalid[i].offset] = (signed char)invalid[i].value;
        cycle();
        CHECK(!reads && !writes);
    }
    for (int i = 0xF; i <= 0x12; ++i) {
        setup();
        players[1][i] = -1;
        cycle();
        CHECK(!writes);
    }
    setup();
    players[1][4] = 4;
    players[0][4] = 1;
    cycle();
    CHECK(!reads && !writes);
    system_bytes[0xF] = 0;
    system_bytes[3] = 1;
    players[0][0x12] = 1;
    cycle();
    check_report("[trinity-ai] Chilly Waters turn=001 P1 CPU arrow=2 from=000/000 next=000/001\n");
    writes = 0;
    players[0][0x12] = 0; // a self-loop cannot establish movement
    cycle();
    CHECK(!writes);
}

static void reject_wrong_decision(void) {
    setup();
    arrow_added();
    arrow_added();
    arrow_selected();
    branch_end();
    open_fork();
    branch_end();
    arrow_selected();
    CHECK(!reads && !writes);
    for (int count = 0; count <= 4; ++count) {
        setup();
        branch_start();
        for (int i = 0; i < count; ++i) arrow_added();
        arrow_selected();
        branch_end();
        CHECK(reads == (count == 2) && writes == (count == 2));
    }
    static const int invalid[] = {-1, 2, 256, INT_MIN, INT_MAX};
    for (unsigned i = 0; i < sizeof invalid / sizeof *invalid; ++i) {
        setup();
        selection = invalid[i];
        cycle();
        CHECK(reads == 1 && !writes);
    }
    setup();
    open_fork();
    arrow_selected();
    arrow_selected();
    branch_end();
    CHECK(!writes);
    branch_start();
    open_fork();
    arrow_selected();
    branch_end();
    branch_end();
    CHECK(!writes);
    open_fork();
    arrow_selected();
    arrow_added();
    branch_end();
    CHECK(!writes);
    cycle();
    arrow_selected();
    branch_end();
    CHECK(writes == 1);
}

static void reject_context_change(void) {
    signed char *fields[] = {
        &system_bytes[1], &system_bytes[2], &system_bytes[3], &system_bytes[0xF],
        &system_bytes[0x4F], &players[1][4], &players[1][0xF], &players[1][0x10]
    };
    for (unsigned i = 0; i < sizeof fields / sizeof *fields; ++i) {
        for (int step = 0; step < 4; ++step) {
            setup();
            memcpy(players[2], players[1], sizeof players[2]); // another valid CPU
            branch_start();
            void (*hooks[])(void) = {arrow_added, arrow_added, arrow_selected, branch_end};
            for (int j = 0; j < 4; ++j) {
                if (j == step) ++*fields[i];
                hooks[j]();
                if (j == step) --*fields[i];
            }
            CHECK(!writes);
        }
    }
}

static void expect_recovery(void) {
    CHECK(!reads && !writes);
    cycle();
    check_report("[trinity-ai] Chilly Waters turn=003 P2 CPU arrow=2 from=001/002 next=008/009\n");
}

static void reject_overlap(void) {
    setup();
    branch_start();
    branch_start();
    cycle(); // third entry while both earlier calls are open
    branch_end();
    branch_end();
    expect_recovery();

    setup();
    branch_start();
    branch_start();
    branch_end();
    cycle(); // sibling inside the same open outer call
    branch_end();
    expect_recovery();

    setup();
    players[1][4] = 0;
    branch_start(); // an unsupported outer call still needs a return
    players[1][4] = 1;
    cycle();
    branch_end();
    expect_recovery();

    setup();
    open_fork();
    players[1][4] = 0;
    branch_start();
    players[1][4] = 1;
    branch_end();
    arrow_selected();
    branch_end();
    expect_recovery();

    setup();
    open_fork();
    arrow_selected();
    branch_start(); // interrupt after the selection
    branch_end();
    branch_end();
    CHECK(reads == 1 && !writes);
    reads = 0;
    expect_recovery();

    setup();
    branch_start();
    arrow_selected(); // invalid event does not retire the outer call
    cycle();
    branch_end();
    expect_recovery();
}

static void reject_depth_overflow(void) {
    setup();
    for (int i = 0; i < 256; ++i) branch_start();
    cycle();
    for (int i = 0; i < 256; ++i) branch_end();
    cycle();
    CHECK(!reads && !writes);
}

// Same scripted turn twice. Only the stand-in consumes the streams or writes
// the game's next route. No random or controller API is linked into these tests.
static unsigned draws, inputs;

static void scripted_turn(int enabled) {
    static const int rolls[] = {4, 1};
    static const int buttons[] = {1, 0};
    setup();
    draws = inputs = 0;
    int steps = rolls[draws++];
    int confirm = buttons[inputs++];
    if (enabled) open_fork();
    selection = rolls[draws++];
    if (enabled) arrow_selected();
    players[1][0x11] = (signed char)(steps + selection);
    players[1][0x12] = (signed char)(confirm + buttons[inputs++]);
    if (enabled) branch_end();
}

static void compare_control(void) {
    signed char control_system[sizeof system_bytes], control_players[sizeof players];
    scripted_turn(0);
    CHECK(!reads && !writes && draws == 2 && inputs == 2);
    memcpy(control_system, system_bytes, sizeof system_bytes);
    memcpy(control_players, players, sizeof players);
    int choice = selection;
    unsigned control_draws = draws, control_inputs = inputs;
    scripted_turn(1);
    CHECK(selection == choice && draws == control_draws && inputs == control_inputs);
    CHECK(memcmp(control_system, system_bytes, sizeof system_bytes) == 0);
    CHECK(memcmp(control_players, players, sizeof players) == 0);
    check_report("[trinity-ai] Chilly Waters turn=003 P2 CPU arrow=2 from=001/002 next=005/001\n");
}

int main(void) {
    all_seats_and_exits();
    completed_choice();
    reject_invalid_state();
    reject_wrong_decision();
    reject_context_change();
    reject_overlap();
    compare_control();
    reject_depth_overflow(); // permanent rejection is deliberate after saturation
    printf("tests/observer.c: %d passed, %d failed, 0 not run\n", passed, failed);
    return failed != 0;
}
