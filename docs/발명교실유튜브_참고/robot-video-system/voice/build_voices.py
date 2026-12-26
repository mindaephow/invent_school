# 캐릭터 목소리 견본 전부 만들기: python build_voices.py  → public/youtube/voices/<캐릭터 id>.wav + voices.json
# 표: 이름 id앞8자리 섞을목소리A 섞을목소리B A비율 높낮이 빠르기 [보통 말의 높이 Hz — 적으면 모든 대사를 이 높이에 맞춘다] (성격을 보고 정함. 고치고 다시 돌리면 된다)
import json, pathlib, sys
import numpy as np
from supertonic import TTS
from make_voice import make, save, OUT

T = """
푸우쌤 6e571d6c-6f21-4d38-9cc1-128412eeab4e M1 M3 1 1.06 1.08 152
하린쌤 4fd185d5-e4b7-43ca-9e5c-19079a9f9b71 F1 F3 .7 1.0 .95
승원이 ac47c0b8-b089-4b32-b8ea-ca962999efae M4 M2 .6 1.08 1.12
보드리 f0cf7e12-885f-44f6-b05b-358a11659041 F5 M5 .7 1.4 1.05
찌릿이 b82fc604-cad5-4c18-8909-f50f92d967b2 F5 M2 .6 1.4 1.1
딱각이 2b7d3678-61e2-40f4-803b-8a5cf0c7619b F4 M3 0.6 1.06 1.02
또박이 d61e1485-f172-4b5d-ba9a-699d5093e8d7 F4 M5 .6 1.1 .9
뚝심이 963d8ac5-0b16-4d51-b497-0913acd6e019 F3 M1 .7 1.15 .9
씽씽이 d5766125-cf3d-4eff-be46-310a5c7567cb F2 M2 .6 1.4 1.15
쭉이 2a544c07-7884-41b2-875d-5c33d60501b1 F1 M4 0.5 1.12 1.0
초롱이 f682eb58-7407-477d-a18e-bba0c5e6c145 F3 F5 0.5 1.28 .92
콕콕이 41fc9350-634d-4039-b055-804a01e2ca0d F2 F4 .6 1.22 1.18
재재 c9e54c8c-5e53-422c-9592-29f708f0c7f7 F5 M3 .85 1.25 1.04
쫑긋이 aa8a9b6f-f4d9-4292-baf3-b78adcf48bd1 F2 M4 .7 1.15 1.25
환이 1f354765-db89-426c-a8c6-52e046b5e397 F1 F2 .5 1.08 .95
기우뚱 11fa1e9d-c1f1-4a6b-9745-08a56d75e549 F1 M5 0.6 1.11 .93
톱니네 6d4752bf-185f-4e4e-acb5-857086b654a3 M4 F3 .5 1.0 1.02
꽉잡 4dcb7735-1aa3-468e-9961-b583abc5ff1f M1 M4 .6 .86 .94
꺾이 fc06cf4e-1c25-4bee-a0d4-7e13e0c5d8a8 F4 F1 .6 1.03 1.1
데굴네 ae375e50-0926-47b2-84ff-3420ba7ea8ef M4 F2 .6 1.12 1.08
요리조리 5dc34f83-7375-4d89-a278-163aab9a5fa4 F2 M2 .5 1.25 1.2
우르릉 bc735d39-1030-4794-9f29-3f8f129a9ff5 F3 M5 .75 1.05 .92
줄줄이 dd6e0fc0-953e-4bd8-b9f8-50d2029cf8db F3 M2 .8 1.4 1.05
두가닥 e6ba7ea8-3baa-479f-81b5-f2eb5c68c024 F2 M4 .7 1.3 1.08
세가닥 e93a922b-8fbb-41df-884b-ddf270abb9ca F5 F3 0.6 1.15 1.0
길쭉이 eed2f174-23d6-4435-9dd5-4005f26cebc4 F4 M1 0.5 1.0 .98
꺾돌이 ce480713-596b-427e-a8bf-dae12c1e6397 F4 M5 .75 1.05 1.06
꼬마판 83f1e9fb-44fd-4b6d-8cdd-d8d00afe0621 F4 M2 0.6 1.4 1.2
판판이 406822b9-bb6e-4041-8de5-d616eaf2023a F1 M1 0.5 1.04 .95
콩꾹이 44f6cbea-6930-4242-9bfc-da14f0d30a5b F1 M4 .5 1.24 1.18
쭉꾹이 b67732d2-5af7-4861-a49a-8cc74d8e6ff0 F3 M4 0.6 1.22 1.0
꾹꾹이 0726ff70-5ca9-4021-9ee2-04771a6a0913 F5 M3 .75 1.12 .9
키다리 b7fc497c-42bb-4bd7-a22e-2726c48840c1 F2 M5 .7 1.0 1.0
땅콩이 2e74d4da-fce2-450f-ad78-e977c3ddebb1 F2 F5 .5 1.28 1.18
조이와 c1f1cf5f-5744-4f36-9a93-1fa28473fa9d F3 M3 0.6 1.35 1.05
동글이 0955aa89-0b1a-48bf-92b9-a19c90f07e55 F5 F1 .6 1.16 .9
렌찌 be3d9b4f-951a-48c2-a3a1-93dcf4ba5cac F1 M3 .7 1.2 1.02
돌돌이 ba731881-3526-42eb-87a0-d7e5a68d773f F3 M5 0.6 1.28 .96
반짝이 d3757fdb-608e-4861-bf8f-4ee1f221540f F2 F1 .7 1.18 1.08
천천이 782e8981-08d3-474d-a65f-98846d9114d5 F5 M4 .75 1.05 .82
리모 fdea5cd3-e4e0-4f71-b60e-4f2bcf1f09c3 F2 M1 0.6 1.0 1.1
뽑기 d3bd4084-32a1-4a6e-af50-3ad4e099eb89 M4 F4 .5 1.2 1.22
헐렁이 686d9b02-d103-40ad-b639-2989fc84a7e9 M3 F3 .6 .96 .86
먼지군 b2d47049-c495-4d8d-9ed1-70ff545390ea M5 M2 .6 .82 .86
엉킴이 0e53ada6-b5b9-4574-ac17-597d6650bc09 F4 M1 .5 .94 1.22
잡음이 15898ef0-a53d-465b-9654-b93ba7c1ce0d F5 M4 .4 1.08 1.28
방전이 94df1d85-71a9-4e97-ab37-a969d3a2cff3 M1 F5 .7 .8 .82
과열이 6988fd88-d661-4b88-84b0-aec36fb5b811 M2 F4 .7 .92 1.26
미끄럼이 e5dce729-9232-4373-91bd-1fb07411ee51 F1 M5 .5 1.06 1.2
교장선생님 f182d3a0-b3b4-4289-a12a-6ca877d0d0c0 M3 M5 .6 .9 .88
교감선생님 8a1a278e-696e-4eb8-baca-bb02436b4169 F3 F4 .5 .96 1.0
담임선생님 a2789718-e5e7-447a-b577-740bfdbcca3a F1 F5 .6 1.04 .92
과학선생님 272dde13-8aa1-4814-b4c6-8d57ac8751b2 M4 M1 .8 1.02 1.08
체육선생님 131191cc-47ae-4c83-bf39-4af6a8870973 M2 M5 .8 .96 1.12
방과후담당 2d4e5fb6-943c-41f9-a62e-46f66420e31f F4 F2 .7 1.0 1.08
데굴이 deguri F2 F5 .6 1.2 .92
"""

voices = {}
for row in T.split("\n"):
    if row:
        name, cid, a, b, w, p, s, *hz = row.split()
        voices[name] = {"id": cid, "mix": {a: float(w), b: round(1 - float(w), 2)}, "pitch": float(p), "speed": float(s), **({"hz": int(hz[0])} if hz else {})}
assert len(voices) == 56 and len({v["id"] for v in voices.values()}) == 56
assert len({(tuple(v["mix"].items()), v["pitch"], v["speed"]) for v in voices.values()}) == 56
(OUT / "voices.json").write_text(json.dumps(voices, ensure_ascii=False, indent=1), encoding="utf-8")

tts = TTS(auto_download=True)
for name, v in voices.items():
    if sys.argv[1:] and name not in sys.argv[1:]: continue  # 이름을 주면 그 캐릭터만 만든다
    text = f"안녕하세요, {name}이에요." if name.endswith(("쌤", "선생님", "담당")) else f"안녕! 나는 {name}야." if (ord(name[-1]) - 0xAC00) % 28 == 0 else f"안녕! 나는 {name}이야."
    wav = make(tts, v, text)
    half = np.interp(np.arange(0, len(wav), tts.sample_rate / 22050), np.arange(len(wav)), wav)
    assert np.abs(half).max() > 0.01, name
    save(OUT / f"{v['id']}.wav", half, 22050)
    print(name, round(len(half) / 22050, 1))
