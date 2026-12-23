<div align="center">
  <a href="https://omruk5689-dev.github.io/omruk5689-dev/">
    <img src="./assets/fuji-lake.svg?v=18" width="1440" alt="A painted Lake Kawaguchi through the seasons: Mount Fuji left of center with curved rock buttresses, ash seams, winding gullies, and faceted snow with glacier tongues below a calm snowline, light cloud veils and layered forested foothills above an open lake and a flowering far-bank grove, framed by full cherry boughs with fresh leaves and moving from spring blossom through summer green, autumn gold, and winter snow, reflected in a rippled lake.">
  </a>
</div>

<p align="center">
  <b>18</b> &nbsp;·&nbsp; PCBs, firmware, and the occasional bodge wire
</p>

<p align="center">
  <a href="https://omruk5689-dev.github.io/omer-portfolio/">OMER.EXE</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/omruk5689-dev?tab=repositories">repositories</a>
</p>

---

I'm 18, and most of my spare time goes into hardware. A lot of what I know came from getting a board wrong and ordering a second revision with a wire already soldered onto the first. I keep chasing that moment when a schematic stops being a drawing and becomes something that blinks, spins, or flies.

EasyEDA Pro and C/C++ take up most of my time. I've built flight controllers, macropads, development boards, and a flight computer for model rockets. MACROPeX is still a favorite because it was the first PCB I took all the way from schematic to a case that actually closed.

The card up top is one SVG, drawn entirely in code. Mount Fuji's concave volcanic cone rises over Lake Kawaguchi above a flowering far-bank grove, its eastern shore filled with cherry crowns. Curved rock buttresses and flank lighting shape the cone, layered with broken ash seams, scoria lenses, and winding erosion gullies that spill into branching scree fans and pebbly rills; hazy forested ridges, layered tree ranks, and thin valley mist ease the mountain into the shore. The snowcap is modeled with sunlit and shaded sectors, fractured snowline outcrops, rock ribs, wind hollows, glacier tongues with flow channels and crevasse shading, and a crater rim and cornice at the summit. Below, the lake deepens from warm reflective shallows into cool blue, crossed by perspective swells, fine ripples, boat wakes, sun glitter, and resting petals. The mountain's reflection is sliced into ripple-shifted bands, its snowcap tinted and faceted, its edges frayed with water and broken glints, while inverted grove crowns and blossom smears hang beneath the far bank. Full cherry boughs frame the scene overhead, with layered canopy lobes, five-petal blossom sprays, and fresh serrated leaves with midribs and veins. Three small boats drift on the open lake. A forty-second CSS loop carries the scene from spring blossom through summer green and autumn gold into winter snow, then back again. Each change is a layered dissolve, not a cut: the shoreline, reflection, foliage, and weather ease across on their own curves while a band of light, a tinted breath of air, and a low lake mist cross the frame. Between turns the painting keeps moving — petals and dandelion down drift, maple, ginkgo, oak, and elm leaves ride the wind and float on the water, snow wanders, birds cross the summer sky, the reeds nod, and the water catches travelling glints. The season key below the card follows the same timing. With reduced motion it rests on spring. There are no scripts and no network calls — just one painted frame at a time.

<details>
<summary>the old avatar</summary>
<br>
<img src="./assets/avatar.jpg" width="150" alt="Omer's avatar">
</details>

### a few things I've built

| project | what it is |
| :--- | :--- |
| **[B2-stealth-FC](https://github.com/omruk5689-dev/B2-stealth-FC)** | An STM32F722 flight controller for RC planes. ICM-20689 IMU, DJI O4 support, and enough UARTs to keep me busy. It taught me how much work goes into a clean power section. |
| **[STAR-FLIGHT](https://github.com/omruk5689-dev/STAR-FLIGHT)** | An RP2350 flight computer for model rockets. IMU, barometer, CAN bus, and onboard flash logging. The first board where I cared more about the data than the blinkenlights. |
| **[MACROPeX](https://github.com/omruk5689-dev/MACROPeX)** | An open-source RP2040 macropad with 9 keys, 3 encoders, RGB, and remappable firmware. My first proper PCB, and still the one on my desk. |
| **[PIXO](https://github.com/omruk5689-dev/PIXO)** | A small ATmega328P dev board with USB-C and a CH340C. My take on the Uno, mostly because I wanted something that fit on a breadboard without hanging off the edge. |
| **[DK-32](https://github.com/omruk5689-dev/DK-32)** | An ESP32 dev board shaped like a Batarang. I wanted to see if the shape could survive a real layout. It did, more or less. |

### tools I reach for

The bench is nothing fancy: a soldering iron, hot air, a logic analyzer, and a 3D printer that complains more than it prints.

- **PCB design:** EasyEDA Pro, schematic capture, multi-layer layout, 3D preview, BOM and Gerber export
- **Firmware:** C, C++, Arduino IDE, PlatformIO, ESP-IDF, QMK, STM32, I2C, SPI, UART, CAN
- **Hardware:** STM32F1/F7, RP2040/RP2350, ESP32, ATmega328P, IMUs, barometers, USB-C, power supplies
- **Workflow:** Git, GitHub, VS Code, Linux, Python, Markdown
- **Bench:** soldering, hot-air rework, logic analyzer, 3D printing

### lately

- Writing STAR-FLIGHT's firmware and losing a little sleep over the CAN bus
- Making OMER.EXE feel more like a game and less like a normal portfolio
- Getting better at firmware architecture, which is a nice way of saying I keep rewriting the same state machine
- Trying not to start another PCB before the current one is finished. I'm losing.

### find me

- Portfolio: [OMER.EXE](https://omruk5689-dev.github.io/omer-portfolio/)
- GitHub: you're already here
- Projects: [repositories](https://github.com/omruk5689-dev?tab=repositories)

Most of my repositories have photos and build notes. If you want to ask about a board, a weird sensor, or why your I2C bus is stuck, open an issue there.
