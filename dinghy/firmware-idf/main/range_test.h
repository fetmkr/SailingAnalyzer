#pragma once
#include "lora.h"
namespace rangetest {
struct Hooks { bool (*startRecording)(const char*); void (*stopRecording)(const char*); };
void begin(Hooks hooks);
bool selected();
bool running();
bool command(const char* line);
void tick(uint32_t now);
void receive(const lora::Rx& packet);
void draw(bool recordingFailed);
void stopRadio();
void sessionNote(char* out, size_t capacity);
} // namespace rangetest
