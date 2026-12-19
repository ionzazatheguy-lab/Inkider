#include "epd.h"

int count = 0;

void setup() {
  Serial.begin(115200);
  display.init(115200);
  display.setRotation(1);  // landscape, 296 x 128
  display.setTextColor(GxEPD_BLACK);

  display.setFullWindow();
  display.firstPage();
  do {
    display.drawRect(0, 0, display.width(), display.height(), GxEPD_BLACK);

    display.setTextSize(2);
    display.setCursor(8, 8);
    display.print("Shapes!");
    display.drawLine(8, 28, 288, 28, GxEPD_BLACK);

    display.drawCircle(30, 56, 18, GxEPD_BLACK);
    display.fillCircle(78, 56, 18, GxEPD_BLACK);
    display.drawTriangle(100, 74, 124, 38, 148, 74, GxEPD_BLACK);
    display.fillTriangle(156, 74, 180, 38, 204, 74, GxEPD_BLACK);
    display.drawRoundRect(212, 38, 32, 36, 8, GxEPD_BLACK);
    display.fillRoundRect(252, 38, 32, 36, 8, GxEPD_BLACK);
    display.drawPixel(10, 90, GxEPD_BLACK);
  } while (display.nextPage());
}

void loop() {
  display.setPartialWindow(4, 92, 200, 30);
  display.firstPage();
  do {
    display.setTextSize(2);
    display.setCursor(8, 100);
    display.print("Count: ");
    display.print(count);
  } while (display.nextPage());

  Serial.println(count++);
  delay(2000);
}