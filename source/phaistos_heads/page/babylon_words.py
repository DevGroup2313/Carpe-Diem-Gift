# writes babylon.json from measured boxes (degrees) and checked lines
import json, os
P = os.path.dirname(os.path.abspath(__file__)) + '/'
BOX = json.load(open(P + 'babylon_boxes.json'))
W = [
 ('palace', 'Palace of Nebuchadnezzar', 'King Nebuchadnezzar II lived beside the great gate, behind walls of baked brick.'),
 ('gardens', 'The Hanging Gardens', 'One of the seven wonders of the ancient world. Nobody has ever found where they stood, so their place here is imagined.'),
 ('way', 'The Processional Way', 'About 120 lions of glazed brick strode along this street. Its two walls open here toward the water, so that you see them both.'),
 ('gate', 'The Ishtar Gate', "Built for King Nebuchadnezzar II, about 575 BC, of brick glazed blue. The dragon was Marduk's animal, the bull Adad's."),
 ('lions', 'The lions of Ishtar', 'The lion was the animal of Ishtar, the goddess of love and of war.'),
 ('ziggurat', 'Etemenanki', 'The stepped tower of the god Marduk. Many link it with the Tower of Babel. An ancient tablet makes it about 91 metres high.'),
 ('ninmah', 'Temple of Ninmah', 'The temple of a great goddess, beside the gate. King Nebuchadnezzar II rebuilt it.'),
 ('town', 'The town', 'Houses of sun-dried brick with flat roofs, close together.'),
 ('west', 'The western bank', 'The Euphrates ran through the middle of the city.'),
 ('barge', 'A gilded barge', "Imagined: a king's barge, waiting by the steps."),
 ('quffa', 'Round boats', 'Baskets made tight with bitumen. Boats of this shape were used on the river into modern times.'),
 ('trader', 'A trading ship', 'Imagined. Goods of every kind came to Babylon by water.'),
 ('landing', 'The landing steps', 'The water before the gate is imagined, and the places are drawn closer together than they stood.'),
]
json.dump(dict(id='babylon', walk=1, name=dict(en='Babylon'), part=dict(en='the Ishtar Gate'), places=[[i] + BOX[i] + [n, l] for i, n, l in W]), open(P + 'babylon.json', 'w'), ensure_ascii=False, indent=0)
print(len(W), 'places')
