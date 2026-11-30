# VIDEO_OR_PHOTO_MANIFEST - OBS-480

## Video

The continuous screen video was recorded by the operator on the iQOO 13 and is
retained **on the operator's phone only**. It was never transferred to this
host, therefore:

| field | value |
|-------|-------|
| host path | NOT AVAILABLE (file never left the phone) |
| size | not measured on host (too large to transfer, operator statement) |
| sha256 | NOT COMPUTABLE on host - no byte copy was made |
| duration | not measured (operator has not supplied the total); frames imply >= 0:37 |
| capture start | immediately before `fastboot reboot` at 19:33:54 host time |
| camera watermark | 2026.11.30 19:31 (camera clock, ~183 s behind host) |

Per task book section 5, a video kept only on the recording device is allowed,
provided the report states the path and hash. Neither could be obtained here;
this is recorded as an explicit gap rather than an omission.

## Frames

Five stills were extracted from that video by the operator and sent over
WeChat. They are byte-identical copies of what the operator extracted; nothing
was re-encoded locally except lossless rotation for reading.

| seq | file | bytes | sha256 | t_kernel |
|-----|------|-------|--------|----------|
| 1 | 0328b60160a8b985320a71d2866b1841.jpg | 753761 | `bdff6e2d97c6bbfa498a5fc351ecb25adc6cb446e0466209675249073233916b` | 5.3-7.0 s |
| 2 | 454afd55d7342fa0c137e473c8f7ea56.jpg | 772961 | `ce50a52d5952842abfe8f39a96892bb7e922ed49b515aeb51df6d3f4022048e8` | ~28 s |
| 3 | ec5ffeee2bd664f9e950b40dc86af17e.jpg | 861810 | `8426fae435ffc6cef600bf5f163a5ec079c2b77b814f35f458cfb39ea6656aee` | 30.503 s |
| 4 | 7502e195bb2a015d2249ffc4f3a23290.jpg | 808475 | `81236cf26780aae4886fefa44cb70716868378c499ce860b7894a3e20f03e3d8` | ~22.6 s |
| 5 | 21600b196ab4308888f4e4e35b68c6cf.jpg | 828441 | `e26936aa3ed95f85a2604b82d00fccb281b8600a39fc13609c3b526dee9e43b5` | 23.147 s |

Source directory on this host (WeChat temp, volatile):

```
<WECHAT_RECV_CACHE>\<session>\<file>.jpg
```

The session directory is a WeChat receive cache and may be purged; the hashes
above are the durable record.

## Provenance chain

1. operator confirmed continuous recording had started, **before** the reboot
   command was issued;
2. `fastboot reboot` at 19:33:54 host time (single reboot, `raw/REBOOT_LOG.txt`);
3. frames show the kernel reset banner `normal_reset_type=NORMALBOOT`,
   `reason=D_P_S_HOLD`, `reset_type=COLD`, which only our cold reboot produces;
4. frame 5 (video 0:30) carries kernel timestamp 23.147 s, matching a ~7 s
   bootloader offset after a 19:33:54 start.

Steps 3 and 4 independently tie the frames to **this** boot, not to an earlier
session, despite the camera watermark reading 19:31.

## Missing frame

No frame covers video 0:40 through the end of the recording. The last supplied
frame is t_kernel 30.503 s. A tail frame (video ~6:16-6:46) is the only item
outstanding for this round.
