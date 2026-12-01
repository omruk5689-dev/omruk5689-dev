<div align="center">
  <a href="https://omruk5689-dev.github.io/omruk5689-dev/">
    <img src="./assets/seasonal-tree.svg?v=1" width="960" alt="A large hexagonal pixel-art scene with a tree, a pond, a wooden swing, and a grassy bank. The scene crossfades through summer, winter, monsoon, autumn, and spring.">
  </a>
  <br>
  <sub>one tree, five seasons — <a href="https://omruk5689-dev.github.io/omruk5689-dev/">click the card</a> to hold a season or let it cycle</sub>
</div>

<h1 align="center">Hi, I'm Omer</h1>

<p align="center">
  <b>18</b> &nbsp;·&nbsp; PCBs, firmware, and the occasional bodge wire
</p>

<p align="center">
  <a href="https://omruk5689-dev.github.io/omer-portfolio/">OMER.EXE</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/omruk5689-dev?tab=repositories">repositories</a>
</p>

---

I'm 18 and I make hardware in my spare time. Most of what I know came from starting a board, getting it wrong, and ordering a second revision with one wire already soldered on. I like the part where a schematic stops being a drawing and turns into something that blinks, spins, or flies.

I mostly work in EasyEDA Pro and C/C++. I've built flight controllers, macropads, development boards, and a flight computer for model rockets. MACROPeX is still one of my favorites because it was the first PCB I took all the way from schematic to a case that actually closed.

The card above is a pixel-art scene I built as a single SVG. A tree, a pond, and a swing move through summer, winter, monsoon, autumn, and spring; each season holds for five seconds and then crossfades into the next. GitHub serves it as an image, so the weather runs on its own. On the [live page](https://omruk5689-dev.github.io/omruk5689-dev/) you can hold a season and watch the clock.

<details>
<summary>the original avatar</summary>
<br>
<img src="./assets/avatar.jpg" width="150" alt="Omer's avatar">
</details>

### projects

| project | what it is |
| :--- | :--- |
| **[B2-stealth-FC](https://github.com/omruk5689-dev/B2-stealth-FC)** | An STM32F722 flight controller for RC planes. ICM-20689 IMU, DJI O4 support, and enough UARTs to keep me busy. It taught me how much work goes into a clean power section. |
| **[STAR-FLIGHT](https://github.com/omruk5689-dev/STAR-FLIGHT)** | An RP2350 flight computer for model rockets. IMU, barometer, CAN bus, and onboard flash logging. The first board where I cared more about the data than the blinkenlights. |
| **[MACROPeX](https://github.com/omruk5689-dev/MACROPeX)** | An open-source RP2040 macropad with 9 keys, 3 encoders, RGB, and remappable firmware. My first proper PCB, and still the one on my desk. |
| **[PIXO](https://github.com/omruk5689-dev/PIXO)** | A small ATmega328P dev board with USB-C and a CH340C. My take on the Uno, mostly because I wanted something that fit on a breadboard without hanging off the edge. |
| **[DK-32](https://github.com/omruk5689-dev/DK-32)** | An ESP32 dev board shaped like a Batarang. I wanted to see if the shape could survive a real layout. It did, more or less. |

### tools I use

I'm comfortable with the usual bench setup: a soldering iron, hot air, a logic analyzer, and a 3D printer that complains more than it prints.

- **PCB design:** EasyEDA Pro, schematic capture, multi-layer layout, 3D preview, BOM and Gerber export
- **Firmware:** C, C++, Arduino IDE, PlatformIO, ESP-IDF, QMK, STM32, I2C, SPI, UART, CAN
- **Hardware:** STM32F1/F7, RP2040/RP2350, ESP32, ATmega328P, IMUs, barometers, USB-C, power supplies
- **Workflow:** Git, GitHub, VS Code, Linux, Python, Markdown
- **Bench:** soldering, hot-air rework, logic analyzer, 3D printing

### what I'm working on

- Writing the firmware for STAR-FLIGHT and losing a little sleep over the CAN bus
- Making OMER.EXE feel more like a game and less like a normal portfolio
- Getting better at firmware architecture, which is a nice way of saying I keep rewriting the same state machine
- Trying not to start another PCB before the current one is finished. I'm losing.

### find me

- Portfolio: [OMER.EXE](https://omruk5689-dev.github.io/omer-portfolio/)
- GitHub: you're already here
- Projects: [repositories](https://github.com/omruk5689-dev?tab=repositories)

Most of my repositories have photos and build notes. If you have a question about a board, a weird sensor, or why your I2C bus is stuck, open an issue in that repo.
