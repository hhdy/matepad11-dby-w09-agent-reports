# R14 regulator / RPMhPD / OPP source semantics audit

- Run: 46249082469
- R14: android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- ACK comparison: android17-6.18.33_r00 / 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Scope: exact public source comparison only; no build or device operation.

R14_TAG=android17-6.18-2026-09_r14
R14_TAG_OBJECT=4ddd8e8c3e672665c51b034b713211c287dcdbaf
R14_COMMIT=26c72498ee16574e937fb78bfbbdd2c4ddf3e806
R14_TREE=d50844ca0c3ef306d8569b6524df2f8fde7607ce
ACK_TAG=android17-6.18.33_r00
ACK_COMMIT=8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a

 drivers/phy/qualcomm/phy-qcom-qmp-ufs.c | 1 +
 drivers/regulator/core.c                | 4 ++++
 2 files changed, 5 insertions(+)

{
  "all_core_contract_checks_pass": true,
  "checks": {
    "devm_pm_domain_attach_list_returns_attached_count": true,
    "devm_pm_opp_set_config_present": true,
    "first_consumer_enable_updates_drms": true,
    "last_consumer_disable_updates_drms": true,
    "opp_config_has_required_dev_index": true,
    "regulator_set_load_enable_count_gated_drms": true,
    "rpmhpd_source_has_mmcx_descriptors": true,
    "rpmhpd_source_has_sm8250_table": true
  },
  "r14_source_file_sha256": {
    "drivers/base/power/common.c": "c64489449ce24c99869c6f54bc25561c5b061e1427f501c1d83913575b19fdc7",
    "drivers/opp/core.c": "121deb0a3410b579b21e597bc09fbd3054600cd1107f8522dc7e9b5fe7359208",
    "drivers/pmdomain/qcom/rpmhpd.c": "a58a0553bb410041fbc42cf6168531b0348e7d2ca393a4059ec79af176a06b9d",
    "drivers/regulator/core.c": "b5c39004dea80083b232ed3bef1079bd1d9df0e8f4e15ee34d87a6a81d6a06c5",
    "include/linux/pm_opp.h": "84406d5f69200e43712584f0d92585831846600dc8b43519a0e27da46720271f"
  }
}

## Interpretation limits
- A source-level API check does not validate the candidate patch, DT schema, board rail topology, runtime votes, or hardware behavior.
- Any changed R14 implementation must be reviewed before carrying forward 6.18.33 assumptions.
