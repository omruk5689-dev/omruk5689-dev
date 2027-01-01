<div align="center">
  <a href="https://omruk5689-dev.github.io/omruk5689-dev/">
    <img src="./assets/fuji-lake.svg?v=19" width="1440" alt="A painted view of Mount Fuji across Lake Kawaguchi, framed by cherry branches and changing through spring blossom, summer green, autumn leaves, and winter snow.">
  </a>
</div>

<p align="center">
  <b>18</b> &nbsp;·&nbsp; PCBs, firmware, and the odd bodge wire
</p>

<p align="center">
  <a href="https://omruk5689-dev.github.io/omer-portfolio/">OMER.EXE</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/omruk5689-dev?tab=repositories">repositories</a>
</p>

---

I'm 18 and spend most of my spare time on hardware. A lot of what I know came from getting a board wrong, then ordering a second revision with a wire already soldered onto the first. I still get a kick out of the point where a schematic stops being a drawing and turns into something that blinks, spins, or flies.

EasyEDA Pro and C/C++ take up most of my time. So far I've built flight controllers, macropads, dev boards, and a flight computer for model rockets. MACROPeX is still my favorite, mostly because it was the first board I took all the way from schematic to a case that actually closed.

The picture above is one SVG drawn entirely in code. It shows Mount Fuji over Lake Kawaguchi, with a snow-capped cone, hazy foothills, a grove of cherry trees along the far shore, and branches hanging into the frame. Three small boats sit on the lake, which carries a broken reflection of the mountain along with ripples, glints, and drifting petals. Every forty seconds the scene moves from spring blossom through summer green and autumn gold into winter snow, then loops back. The seasons cross-fade rather than cut: petals, leaves, snow, birds, dragonflies, and mist drift through while the shore, water, and branches change color at slightly different speeds. The season key under the picture follows along. It's all CSS inside the SVG, with no scripts and no network calls, and with reduced motion turned on it stays on spring.

<details>
<summary>my old avatar</summary>
<br>
<img src="./assets/avatar.jpg" width="150" alt="An older avatar I used before this one">
</details>

### a few things I've built

| project | what it is |
| :--- | :--- |
| **[B2-stealth-FC](https://github.com/omruk5689-dev/B2-stealth-FC)** | An STM32F722 flight controller for RC planes, with an ICM-20689 IMU, DJI O4 support, and enough UARTs to keep me busy. This one taught me how much work a clean power section really takes. |
| **[STAR-FLIGHT](https://github.com/omruk5689-dev/STAR-FLIGHT)** | An RP2350 flight computer for model rockets. It has an IMU, barometer, CAN bus, and onboard flash logging. It was the first board where I cared more about the data than the blinkenlights. |
| **[MACROPeX](https://github.com/omruk5689-dev/MACROPeX)** | An open-source RP2040 macropad with 9 keys, 3 encoders, RGB, and remappable firmware. My first real PCB, and it's still the one sitting on my desk. |
| **[PIXO](https://github.com/omruk5689-dev/PIXO)** | A small ATmega328P dev board with USB-C and a CH340C. It's my take on the Uno, mainly because I wanted something that fit on a breadboard without hanging over the edge. |
| **[DK-32](https://github.com/omruk5689-dev/DK-32)** | An ESP32 dev board shaped like a Batarang. I wanted to see whether the shape could survive a real layout. It mostly did. |

### tools I reach for

Nothing fancy on my bench: a soldering iron, hot air, a logic analyzer, and a 3D printer that complains more than it prints.

- **PCB design:** EasyEDA Pro, schematic capture, multi-layer layout, 3D preview, BOM and Gerber export
- **Firmware:** C, C++, Arduino IDE, PlatformIO, ESP-IDF, QMK, STM32, I2C, SPI, UART, CAN
- **Hardware:** STM32F1/F7, RP2040/RP2350, ESP32, ATmega328P, IMUs, barometers, USB-C, power supplies
- **Workflow:** Git, GitHub, VS Code, Linux, Python, Markdown
- **Bench:** soldering, hot-air rework, logic analyzer, 3D printing

### lately

- Writing STAR-FLIGHT's firmware and losing a bit of sleep over the CAN bus
- Trying to make OMER.EXE feel more like a game and less like a normal portfolio
- Getting better at firmware architecture, which mostly means rewriting the same state machine
- Not starting another PCB until the current one is done. I'm losing.

### find me

- Portfolio: [OMER.EXE](https://omruk5689-dev.github.io/omer-portfolio/)
- GitHub: you're already here
- Projects: [repositories](https://github.com/omruk5689-dev?tab=repositories)

Most of my repos have build notes and photos. If you've got a question about a board, a strange sensor, or an I2C bus that won't cooperate, open an issue and I'll take a look.
