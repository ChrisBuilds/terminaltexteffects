# Spray

![Characters fly from a single point and settle into the text](../img/effects_demos/spray_demo.webp)

## Quick Start

``` py title="spray.py"
from terminaltexteffects.effects.effect_spray import Spray

effect = Spray("YourTextHere")
with effect.terminal_output() as terminal:
    for frame in effect:
        terminal.print(frame)
```

## How far have the characters traveled by frame 8?

Set `effect.effect_config.movement_speed_range = (0.2, 0.4)` before you iterate. Spray picks a speed between
those values for each character. For one speed throughout, give both ends the same value, such as `(0.4, 0.4)`.

Compare the right edge of these two frames. Both sprays start at the middle of the left edge. At the lower
speeds, letters still overlap and the right side is empty. At the higher speeds, every row already reads
`0123456789ABCDEFGHI`. The bars mark the canvas edges.

<!-- tte-example: spray-frames -->
```text
(0.2, 0.4)
|0123567 AC         |
|012346BAFCI        |
|0123468FDIFGH      |
|012346AFDHIHI      |
|01235679  C        |
(2.4, 2.8)
|0123456789ABCDEFGHI|
|0123456789ABCDEFGHI|
|0123456789ABCDEFGHI|
|0123456789ABCDEFGHI|
|0123456789ABCDEFGHI|
```

### Reproduce the comparison

Resetting the seed keeps the random choices consistent between runs. Only the speed range changes.
`islice` skips the first seven frames so you can inspect the eighth without playing the whole effect.

<!-- tte-example: spray-speed -->
```python
import random
from itertools import islice

from terminaltexteffects.effects import Spray

for speeds in ((0.2, 0.4), (2.4, 2.8)):
    random.seed(1)
    effect = Spray("0123456789ABCDEFGHI\n" * 5)
    effect.effect_config.spray_position = "w"
    effect.effect_config.spray_volume = 1.0
    effect.effect_config.movement_speed_range = speeds
    effect.terminal_config.ignore_terminal_dimensions = True
    effect.terminal_config.frame_rate = 0
    effect.terminal_config.no_color = True
    print(speeds)
    frame = next(islice(effect, 7, None))
    for row in frame.splitlines():
        print(f"|{row}|")
```

## Reference

::: terminaltexteffects.effects.effect_spray
