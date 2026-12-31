#pragma once
#include <stdint.h>
#include <string.h>

// Bench use with a 50 ohm attenuator only. No power selection persists.
namespace bench {
constexpr int levels[] = {0, 4, 8, 12, 16, 20, 22};
constexpr int steps = sizeof(levels) / sizeof(*levels);
constexpr int repeats = 3;
constexpr int samples = 5;
constexpr int max_ms = 3000;

enum class Action { None, Test, Sweep, Tone, Stop, Status, Help, Invalid };
struct Request {
    Action action = Action::None;
    int dbm = 8;
    int ms = 0;
};
inline bool valid_power(int dbm) {
    return (dbm >= 0 && dbm <= 8 && dbm % 2 == 0) ||
           dbm == 12 || dbm == 16 || dbm == 20 || dbm == 22;
}
inline bool number(const char *s, int &value) {
    if (!s || !*s) return false;
    value = 0;
    for (; *s; ++s) {
        if (*s < '0' || *s > '9' || value > 999) return false;
        value = value * 10 + *s - '0';
    }
    return true;
}
inline Request parse(char *line) {
    char *rest = nullptr;
    const char *delim = " \t";
    const char *cmd = strtok_r(line, delim, &rest);
    if (!cmd) return {};
    if (!strcmp(cmd, "stop")) return {Action::Stop};
    const char *a = strtok_r(nullptr, delim, &rest);
    const char *b = strtok_r(nullptr, delim, &rest);
    if (strtok_r(nullptr, delim, &rest)) return {Action::Invalid};
    if (!a && !strcmp(cmd, "help")) return {Action::Help};
    if (!a && !strcmp(cmd, "status")) return {Action::Status};
    if (!a && !strcmp(cmd, "sweep")) return {Action::Sweep};
    int power = 8, ms = 0;
    if (a && (!number(a, power) || !valid_power(power))) return {Action::Invalid};
    if (!b && !strcmp(cmd, "test")) return {Action::Test, power};
    if (!strcmp(cmd, "cw") && number(b, ms) && ms >= 10 && ms <= max_ms)
        return {Action::Tone, power, ms};
    return {Action::Invalid};
}

struct Console {
    char line[48]{};
    unsigned n = 0;
    bool reject = false;
    void clear() { n = 0; reject = false; }
    Request feed(uint8_t c) {
        if (c == 3 || c == '!') { clear(); return {Action::Stop}; }
        if (c == '\r' || c == '\n') {
            line[n] = 0;
            Request r = reject ? Request{Action::Invalid} : parse(line);
            clear();
            return r;
        }
        if ((c < 32 && c != '\t') || c > 126 || n >= sizeof(line)-1) reject = true;
        else if (!reject) line[n++] = char(c);
        return {};
    }
};

// Optional build for fitted switches. A press already held at boot or on stop
// must be released first. B2 has priority, even during the 2 s quiet periods.
struct Buttons {
    bool armed = false, pressing = false, prev = false;
    int64_t edge = 0, down = 0;
    Request poll(int64_t now, bool b1, bool b2, bool running) {
        if (running || b2) {
            armed = pressing = false;
            edge = now; prev = b1;
            return {b2 && running ? Action::Stop : Action::None};
        }
        if (prev != b1) { prev = b1; edge = now; }
        if (!armed) {
            if (!b1 && now-edge >= 80) armed = true;
            return {};
        }
        if (now-edge < 30) return {};
        if (b1 && !pressing) { pressing = true; down = edge; }
        if (!b1 && pressing) {
            pressing = false;
            const auto held = edge-down;
            if (held < 30 || held > 5000) return {};
            return {held >= 1500 ? Action::Sweep : Action::Test};
        }
        return {};
    }
};

struct Pulse {
    int dbm, on_ms, gap_ms, round, step, sample;
};
struct Program {
    Request request{};
    int index = 0;
    int64_t deadline = 0;
    bool on = false;
    bool running() const { return request.action != Action::None; }
    bool start(Request r, int64_t now) {
        if (running() || !valid_power(r.dbm)) return false;
        if (r.action == Action::Tone) {
            if (r.ms < 10 || r.ms > max_ms) return false;
        } else if (r.action != Action::Test && r.action != Action::Sweep) return false;
        request = r; index = 0; on = false; deadline = now;
        return true;
    }
    Pulse next() const {
        if (request.action == Action::Tone) return {request.dbm, request.ms, 0, 1, 1, 1};
        if (request.action == Action::Test) return {request.dbm, 400, 250, 1, 1, index+1};
        const int stage = index / samples;
        const int step = stage % steps;
        // Encode each setting by duration so missing rows in Scope cannot
        // silently shift all subsequent labels. Each group spans 1000 ms.
        const int ms = 60 + 20*step;
        const int gap = index%samples == samples-1 ? 2000 : (1000-samples*ms)/(samples-1);
        return {levels[step], ms, gap, stage/steps+1, step+1, index%samples+1};
    }
    void began(int64_t now) { on = true; deadline = now + next().on_ms; }
    void ended(int64_t now) {
        const int count = request.action == Action::Tone ? 1 :
                          request.action == Action::Test ? samples : samples*steps*repeats;
        deadline = now + next().gap_ms;
        on = false;
        if (++index >= count) cancel();
    }
    void cancel() { *this = Program{}; }
};
}
