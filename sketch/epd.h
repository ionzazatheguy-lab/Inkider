// One display API for both targets: real panel on Arduino, pygame on PC.
#pragma once

#ifdef ARDUINO
// ---------- Real hardware (XIAO ESP32C3 + 2.9" panel) ----------
#include <GxEPD2_BW.h>
// Change the driver class if your panel differs (see GxEPD2 examples).
GxEPD2_BW<GxEPD2_290_T94_V2, GxEPD2_290_T94_V2::HEIGHT>
    display(GxEPD2_290_T94_V2(/*CS=*/D1, /*DC=*/D3, /*RST=*/D4, /*BUSY=*/D2));

#else
// ---------- PC emulator ----------
// Every call prints one line for emulator.py. Colour: 0 = black, 1 = white.
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <thread>

#define GxEPD_BLACK 0x0000
#define GxEPD_WHITE 0xFFFF
#define PROGMEM

inline void delay(unsigned long ms) {
  fflush(stdout);
  std::this_thread::sleep_for(std::chrono::milliseconds(ms));
}
inline unsigned long millis() {
  using namespace std::chrono;
  static auto start = steady_clock::now();
  return duration_cast<milliseconds>(steady_clock::now() - start).count();
}

struct FakeSerial {  // Serial output goes to your terminal, not the display
  void begin(long) {}
  template <class T> void print(T v) { std::cerr << v; }
  template <class T> void println(T v) { std::cerr << v << std::endl; }
  void println() { std::cerr << std::endl; }
} Serial;

class EmuDisplay {
  int rot = 0, cx = 0, cy = 0, size = 1;
  bool partial = false;
  uint16_t textColor = GxEPD_WHITE;  // same default as Adafruit_GFX

  static int ink(uint16_t c) { return c == GxEPD_BLACK ? 0 : 1; }

  void putChar(char ch) {
    if (ch == '\r') return;
    if (ch == '\n') { cx = 0; cy += 8 * size; return; }
    if (cx + 6 * size > width()) { cx = 0; cy += 8 * size; }
    printf("CHAR %d %d %d %d %d\n", cx, cy, size, ink(textColor), (unsigned char)ch);
    cx += 6 * size;
  }

 public:
  int width() const { return rot % 2 ? 296 : 128; }
  int height() const { return rot % 2 ? 128 : 296; }

  void init(long = 0) {}
  void hibernate() {}
  void setRotation(int r) { rot = r & 3; printf("SIZE %d %d\n", width(), height()); }

  // ----- shapes (same names as Adafruit_GFX / GxEPD2) -----
  void fillScreen(uint16_t c) { printf("FILL %d\n", ink(c)); }
  void drawPixel(int x, int y, uint16_t c) { printf("PIXEL %d %d %d\n", x, y, ink(c)); }
  void drawLine(int x0, int y0, int x1, int y1, uint16_t c) {
    printf("LINE %d %d %d %d %d\n", x0, y0, x1, y1, ink(c));
  }
  void drawRect(int x, int y, int w, int h, uint16_t c) {
    printf("RECT %d %d %d %d %d\n", x, y, w, h, ink(c));
  }
  void fillRect(int x, int y, int w, int h, uint16_t c) {
    printf("FRECT %d %d %d %d %d\n", x, y, w, h, ink(c));
  }
  void drawCircle(int x, int y, int r, uint16_t c) {
    printf("CIRCLE %d %d %d %d\n", x, y, r, ink(c));
  }
  void fillCircle(int x, int y, int r, uint16_t c) {
    printf("FCIRCLE %d %d %d %d\n", x, y, r, ink(c));
  }
  void drawTriangle(int x0, int y0, int x1, int y1, int x2, int y2, uint16_t c) {
    printf("TRI %d %d %d %d %d %d %d\n", x0, y0, x1, y1, x2, y2, ink(c));
  }
  void fillTriangle(int x0, int y0, int x1, int y1, int x2, int y2, uint16_t c) {
    printf("FTRI %d %d %d %d %d %d %d\n", x0, y0, x1, y1, x2, y2, ink(c));
  }
  void drawRoundRect(int x, int y, int w, int h, int r, uint16_t c) {
    printf("RRECT %d %d %d %d %d %d\n", x, y, w, h, r, ink(c));
  }
  void fillRoundRect(int x, int y, int w, int h, int r, uint16_t c) {
    printf("FRRECT %d %d %d %d %d %d\n", x, y, w, h, r, ink(c));
  }
  void drawBitmap(int x, int y, const uint8_t *bmp, int w, int h, uint16_t c) {
    int stride = (w + 7) / 8;
    for (int j = 0; j < h; j++)
      for (int i = 0; i < w; i++)
        if (bmp[j * stride + i / 8] & (0x80 >> (i % 8))) drawPixel(x + i, y + j, c);
  }

  // ----- text -----
  void setCursor(int x, int y) { cx = x; cy = y; }
  void setTextSize(int s) { size = s > 0 ? s : 1; }
  void setTextColor(uint16_t c) { textColor = c; }
  template <class T> void print(T v) {
    std::ostringstream out;
    out << std::fixed << std::setprecision(2) << v;
    for (char ch : out.str()) putChar(ch);
  }
  void print(uint8_t v) { print((int)v); }
  template <class T> void println(T v) { print(v); putChar('\n'); }
  void println() { putChar('\n'); }

  // ----- refresh (same page loop as GxEPD2) -----
  void setFullWindow() { printf("WINDOW 0 0 %d %d\n", width(), height()); partial = false; }
  void setPartialWindow(int x, int y, int w, int h) {
    printf("WINDOW %d %d %d %d\n", x, y, w, h);
    partial = true;
  }
  void firstPage() { fillScreen(GxEPD_WHITE); }
  bool nextPage() { display(partial); return false; }
  void display(bool isPartial = false) {
    printf("SHOW %d\n", isPartial ? 1 : 0);
    delay(isPartial ? 300 : 2000);  // roughly how long e-ink takes
  }
} display;

void setup();
void loop();
int main() {
  setup();
  while (true) { loop(); delay(1); }
}
#endif