#include <stdint.h>
#include <stdlib.h>

typedef struct { uint64_t x, y; } Pair;
typedef uint64_t (*Callback)(uint64_t, uint64_t);
typedef struct { Callback notify; uint64_t owner; } Session;
static Session *session;
static uint64_t allocations, releases, calls;

int32_t probe_start(Callback notify, uint64_t owner, int32_t abort_setup) {
    if (session || !notify) return -1;
    Session *candidate = malloc(sizeof *candidate);
    if (!candidate) return -2;
    allocations++;
    if (abort_setup) {
        free(candidate);
        releases++;
        return -3;
    }
    *candidate = (Session){notify, owner};
    session = candidate;
    return 0;
}

int32_t probe_apply(const Pair *pair, uint64_t *buffer, size_t len) {
    if (!session) return -1;
    if (!pair || !buffer || len != 2) return -2;
    buffer[0] += pair->x;
    buffer[1] += pair->y;
    calls++;
    return session->notify(session->owner, buffer[0] + buffer[1]) == 26 ? 0 : -4;
}

void probe_stop(void) {
    if (session) {
        session->notify = NULL;
        free(session);
        releases++;
        session = NULL;
    }
}

uint64_t probe_counts(void) {
    return allocations * 100 + releases * 10 + calls;
}
