"""숨은그림의 큰 그림 목록. 그림을 더하려면 indoors.py나 outdoors.py에 그리고, SCENES 맨 뒤와 ROUND의 알맞은 자리에 한 줄씩 더한다.

값은 장면에 이미 비슷한 것이 그려져 있어 아이가 헷갈릴 물건(여덟 가지까지)."""

# 판 번호(진행 기록)는 이 차례로 정해지므로 순서를 바꾸거나 빼지 않는다. 처음 네 장은 2026-12-25에 먼저 나갔다.
SCENES = dict(
    shop=[],
    toys=['watch'],
    green=['bird'],
    harbor=['bell', 'shell', 'bird', 'spoon'],
    winter=[],
    glass=['bird'],
    camp=[],
    market=['bird'],
    library=['glasses', 'scroll', 'feather', 'watch'],
    train=['watch', 'scroll'],
    clock=['watch', 'scroll'],
    space=['watch', 'scroll', 'snail'],
    bakery=['spoon'],
    balloon=['scroll'],
    undersea=['shell', 'snail'],
    windmill=[],
    herbs=[],
    night=['boat'],
    jungle=['snail', 'bird', 'scroll', 'shell'],
    mill=['duck'],
    spa=[],
    desert=['duck', 'scroll'],
    sheep=['yarn'],
    post=['watch'],
    toymaker=[],
    canal=['duck'],
    pottery=[],
    music=['bell'],
    museum=['snail', 'scroll', 'shell'],
    ship=['bird', 'watch', 'scroll'],
)
# 나오는 차례. 모든 그림이 한 번씩 나온 뒤에 다시 나온다. 비슷한 곳(온실, 바닷가, 공방, 시장)은 떼어 놓았다.
ROUND = '''shop camp green market clock winter library balloon toys undersea sheep night museum jungle bakery harbor train windmill space desert glass post mill music ship herbs spa toymaker canal pottery'''.split()
assert sorted(ROUND) == sorted(SCENES)
