"""Short verification words both buddies see during pairing.

Both sides derive the same four words from the two device IDs, so you can
check over the phone or chat that you really paired with your buddy's NAS.
"""
import hashlib

WORDS = (
    "acorn amber anchor apple arrow aspen atlas aurora badger bamboo banjo barley basil beacon bear birch "
    "bison blaze bloom bolt bramble breeze brick bridge brook bubble cactus camel canoe canyon cargo carrot "
    "castle cedar cello chalk cherry cliff clover cobalt comet copper coral cotton crane crater crystal cypress "
    "daisy delta desert dingo dolphin dragon drum dune eagle echo ember emerald falcon fern fiddle fjord "
    "flame flint fog forest fossil fox frost galaxy garnet geyser ginger glacier globe goose granite grape "
    "gravel grove gull harbor hazel heron hickory honey horizon husky ibex iceberg indigo iris island ivory "
    "jade jaguar jasmine jelly juniper kayak kelp kettle kiwi koala lagoon lantern lark lava lemon lilac "
    "lime linden lizard llama lotus lynx magnet mango maple marble meadow melon mesa meteor mint mist "
    "moose moss mountain nebula nectar nickel nutmeg oak oasis ocean olive onyx opal orbit orchid otter "
    "owl oyster paddle panda papaya parrot pearl pebble pecan pelican pepper pine planet plum polar pony "
    "poppy prairie puffin pumpkin quartz quill rabbit radar raven reef ridge river robin rocket ruby "
    "saffron sage salmon sapphire saturn shell sierra silver sparrow spruce squid star stone summit "
    "sunset swan tango thistle thunder tiger timber topaz tornado trout tulip tundra turtle valley "
    "vanilla velvet violet volcano walnut walrus wave willow wind wolf yak yarrow zebra zephyr zinc "
    "alpine antler basin beetle biscuit blossom bonfire buffalo canvas cashew cobra condor cricket "
    "dahlia dove elm falconet fig finch flamingo gecko gondola hammock hedgehog hornet igloo jackal "
    "kernel lobster magpie marsh mosaic narwhal nugget ocelot orca pagoda panther pistachio quokka "
    "raccoon sequoia sherpa skylark sloth tapir toucan umber wren"
).split()

assert len(WORDS) >= 256, len(WORDS)


def pair_words(id_a: str, id_b: str, count: int = 4) -> list:
    a, b = sorted([id_a.upper(), id_b.upper()])
    digest = hashlib.sha256(f"buddy-backup-pairing|{a}|{b}".encode()).digest()
    return [WORDS[digest[i]] for i in range(count)]


def pair_id(id_a: str, id_b: str) -> str:
    a, b = sorted([id_a.upper(), id_b.upper()])
    return hashlib.sha256(f"{a}|{b}".encode()).hexdigest()[:16]
