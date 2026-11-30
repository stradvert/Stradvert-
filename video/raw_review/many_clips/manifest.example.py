# manifest.py (lives in the project folder): every file of the trip found on his Drive. (group, title, drive id, bytes)
# A group is one Drive folder. List each folder with the Drive connector (search: '<folder id>' in ancestors) and copy the title, id and size.
# To find folders he did not name: search folders by the date window of the trip (createdTime between the first and last upload),
# then by words in the title. A brand folder he rules out stays out. The same file can sit in two folders (same name and size): list it once.
FILES = [
 ('broll', 'IMG_0001.MOV', '<drive file id>', 68641447),
 ('broll', 'brolls wide.mp4', '<drive file id>', 802056466),
 ('client_a', 'IMG_0101.MOV', '<drive file id>', 190062397),
 ('client_b', 'client b raws.mp4', '<drive file id>', 938664877),
]
LOCAL = {}        # group: folder of files already on the server from an earlier job (they are read in place, not fetched again)
