LOOP DEVICE -> APEX PACKAGE MAP, BYTE-EXACT
================================================================================
Method: the five `loopN: detected capacity change from 0 to N` values on screen are
converted to bytes (N x 512) and matched against the `apex_payload.img` file_size of
every APEX container that can be decoded on the host. No value is inferred from
context; a row is marked EXACT only when payload_size / 512 equals the loop capacity
with zero remainder.

Result table (also in raw/S_02_loop_capacity_arithmetic.txt):

  loop    sectors        bytes   matched payload                       fs     verdict
  ------------------------------------------------------------------------------------
  loop0     83480     42741760   com.android.i18n.apex     42,741,760  ext4   EXACT
  loop1    225960    115691520   com.android.vndk.v30.apex 115,691,520 ext4   EXACT
  loop3    126216     64622592   com.android.virt.apex     64,622,592  erofs  EXACT
  loop2     24680     12636160   (no exact match)                        -     UNPROVEN
  loop4      1704       872448   com.android.tzdata.apex      872,448  ext4   EXACT

Cross-checks that make the four EXACT rows trustworthy:

  * loop3 capacity 126216 sectors belongs to the ONLY erofs payload in the set, and
    the kernel line for loop3 is the ONLY erofs line (35.005076). Type matches size
    match, independently.
  * loop1 = 115,691,520 B is the exact size of the payload extracted from
    /vendor/apex/com.android.vndk.v30.apex in the previous round
    (container sha256 6a5003566a11adf7..., payload ext4, 28,243 blocks, 624 inodes).
  * loop4 = 872,448 B is the exact payload size of com.android.tzdata.apex, the only
    APEX in this image tiny enough to mount as a 426 KiB filesystem.
  * All four EXT4-fs lines print the same UUID 7d1522e1-9dfa-5edb-a43e-98e3a4d20250,
    which is exactly the s_uuid stored in every payload ext4 superblock in this
    image (verified on host across all 15 decodable payloads). The shared UUID is a
    property of this build, not a corruption, and it is harmless here because apexd
    mounts by loop device, not by UUID. It does mean by-UUID lookups over /apex are
    ambiguous.

The UNPROVEN row:

  loop2 = 24,680 sectors = 12,636,160 B. The nearest payload is com.android.runtime
  at 12,640,256 B = 24,688 sectors, i.e. exactly 4,096 B (one block) more. There are
  two readings and I will not pick one without more evidence:

    (a) it IS com.android.runtime and the loop device was created with a size limit
        one block short of the payload, or
    (b) it is a .capex package whose payload I cannot decode on the host (the .capex
        containers wrap an `original_apex` zip inside a compressed EROFS extent, so
        30 of the 45 packages have no readable payload size).

  Note that 24680 appears as a loop capacity in BOTH the pre-patch and the post-patch
  boot, so the number itself is stable and is not a transcription error.

Membership consequence:

  The classic AOSP bootstrap set is small, but the empirical set here is five, and it
  includes two packages that live outside /system/apex:

    /system/apex/com.android.i18n.apex              (loop0)
    /vendor/apex/com.android.vndk.v30.apex          (loop1)
    /system/apex/com.android.virt.apex              (loop3, erofs)
    /system/apex/com.android.tzdata.apex            (loop4)
    unresolved                                      (loop2)

  This corrects the previous round's statement that apexd-bootstrap only scans
  /system/apex. It scans the vendor APEX directory too, and it mounts
  com.android.vndk.v30 during bootstrap - which means the VNDK30 library set IS
  available before linker configuration is finalised, withdrawing the earlier
  "VNDK30 not yet active at linkerconfig time" explanation for the vndkcore.libraries
  ENOENT warning.

Mount ordering:

  The order is not the loop index order: loop1 at 34.916, loop3 at 35.005, then
  loop0 at 35.136, loop4 at 35.150, loop2 at 35.227. Order also differs from the
  pre-patch boot, where the erofs mount was the last line. That is consistent with
  apexd mounting packages on more than one thread, and it is the reason the
  pre-patch screen stopped at "erofs mounted" while this one continued for three
  more mounts.
