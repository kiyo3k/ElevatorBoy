import machine

# SYSINFO: CHIP_ID レジスタの物理アドレス (0x40000000) を読み出す
chip_id = machine.mem32[0x40000000]

# 最上位4ビットを抽出してリビジョン番号を特定
revision = (chip_id >> 28) & 0x0F

print(f"Revision Number: {revision}")
if revision == 2:
    print("Result: A2 Stepping")
elif revision == 3:
    print("Result: A4 Stepping")