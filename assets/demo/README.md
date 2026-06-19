# Demo Media

Place your demo video, GIF, or simulation link here.

## Demo Checklist

- [ ] `demo_video.mp4` — 30–60 second demo clip
- [ ] `demo.gif` — Animated GIF (10–15 s) showing door → LED change → mobile update
- [ ] Wokwi simulation link (online, no hardware needed for viewers)

## Creating a GIF from Video

```bash
# Using ffmpeg (free, cross-platform)
ffmpeg -i demo_video.mp4 -vf "fps=10,scale=480:-1" -loop 0 demo.gif
```

## Wokwi Simulation

Wokwi supports Raspberry Pi Pico W + reed switch. Create a project at
https://wokwi.com/projects/new/micropython-pi-pico-w and paste the firmware code.
Share the link here so visitors can run the simulation without hardware.
