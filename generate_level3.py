import json

def write_level(filename, lines):
    max_len = max(len(l) for l in lines)
    padded = [l.ljust(max_len, ' ') for l in lines]
    with open(f"levels/{filename}", "w") as f:
        json.dump({"map": padded}, f, indent=4)

l3 = [
    "1" * 150,
    "1                                                                                                                                                     1",
    "1                                          F        F                            E         F         A                 F                              1",
    "1                 F                                                                                                                                   1",
    "1           11111111111111                     11111111111111111111                     111111111111111111                        111             1",
    "1                           E    A   F                                  F                                        F                                    1",
    "1                                                                                                                                                     1",
    "1                                        E                 F                  E                                                                       1",
    "1                                                                                                                                                     1",
    "1                           111                                                              111                                                      1",
    "1            F              111             E                                                111           E              F                       1",
    "1                           111                                F                             111                                                      1",
    "1P          A               111           4B4                          A                     111           A     C                      G         1",
    "1111111111111           11111111111111111           111111111111111111111111111111           11111111111111111111111           1111111111111111111111",
    "1111111111111           11111111111111111           111111111111111111111111111111           11111111111111111111111           1111111111111111111111"
]
write_level("level3.json", l3)
print("Level 3 generated without flames and with MORE ENEMIES!")
