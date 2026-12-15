# script: parts
# Every number the cars live by. A car is parts in the cells of a grid, each cell CELL
# pixels across, and 32 pixels is a metre.
#
# Forces are counted the way push() counts them: how much speed (pixels per step) it
# gives a thing of weight 1 in one step. Gravity is 0.3 of that for each 1 of weight,
# so a balloon that lifts 0.95 can hold up a weight of 3.
#
# strength is the hardest pull in one step a part's joints take (physics_join's
# strength). Where two parts meet the joint takes halfway between the two, so steel beside
# a crate makes a better joint than another crate would.

VIEW_W, VIEW_H = 960, 540
CELL = 32
METER = 32

PARTS = {
    "driver": {"name": "Bandit", "object": "Bandit", "price": 0, "weight": 2.0, "strength": 16.5,
               "tell": "The driver. Every car needs one, and Bandit has to cross the finish line."},
    "crate": {"name": "Crate", "object": "Crate", "price": 2, "weight": 1.0, "strength": 12.75,
              "tell": "Holds other parts together. Light and cheap, but it snaps in a hard crash."},
    "steel": {"name": "Steel frame", "object": "Steel", "price": 5, "weight": 2.0, "strength": 45,
              "tell": "Much stronger than a crate, and twice as heavy."},
    "wheel": {"name": "Cart wheel", "object": "CartWheel", "price": 3, "weight": 0.8, "strength": 15,
              "radius": 12, "grip": 0.4,
              "tell": "Off a shopping cart. Rolls fine, slips on steep hills. Hangs from the part next to it."},
    "tire": {"name": "Truck tire", "object": "Tire", "price": 6, "weight": 1.4, "strength": 39,
             "radius": 15, "grip": 2.2,
             "tell": "Grips hills and takes big bumps. Heavier than a cart wheel."},
    "motor": {"name": "Motor", "object": "Motor", "price": 8, "weight": 2.5, "strength": 16.5, "force": 2.1,
              "tell": "Turns every wheel on the car. Hold Right to drive and Left to back up. Two motors pull twice as hard."},
    "fan": {"name": "Fan", "object": "Fan", "price": 6, "weight": 1.2, "strength": 15, "force": 0.8, "turns": True,
            "tell": "Pushes the way its arrow points, for as long as you like. Up turns the fans on and off."},
    "rocket": {"name": "Soda rocket", "object": "Rocket", "price": 5, "weight": 1.0, "strength": 16.5,
               "force": 1.6, "burn": 45, "turns": True,
               "tell": "One big push the way its arrow points, then it's empty. Space sets off the next one."},
    "balloon": {"name": "Balloon", "object": "Balloon", "price": 4, "weight": 0.2, "strength": 15, "force": 0.95,
                "tell": "Lifts whatever it's tied to. Down lets one go."},
    "spring": {"name": "Spring", "object": "Spring", "price": 4, "weight": 1.0, "strength": 36,
               "tell": "Goes between the car and a wheel. Soaks up bumps and landings, so the whole car holds together better."},
    "umbrella": {"name": "Umbrella", "object": "Umbrella", "price": 4, "weight": 0.4, "strength": 24, "force": 0.4,
                 "tell": "Put it on top. It opens by itself when you fall, and lets you down gently."},
    "snow": {"name": "Snow tire", "object": "SnowTire", "price": 7, "weight": 1.4, "strength": 39,
             "radius": 15, "grip": 2.0, "ice": 60,
             "tell": "Spikes all round. The only wheel that grips ice."},
    "drum": {"name": "Float drum", "object": "Drum", "price": 4, "weight": 1.0, "strength": 30,
             "tell": "Full of air. Holds a car up in water."},
    "paddle": {"name": "Paddle wheel", "object": "Paddle", "price": 6, "weight": 1.4, "strength": 33,
               "radius": 15, "grip": 0.6,
               "tell": "A motor turns it, and it pushes you along in water. On land it rolls like a cart wheel."},
}
PART_ORDER = ["driver", "crate", "wheel", "motor", "tire", "snow", "paddle", "steel", "spring", "drum", "umbrella", "fan", "rocket", "balloon"]
WHEELS = ("wheel", "tire", "snow", "paddle")
ON_TOP = ("balloon", "umbrella")       # nothing can be fixed to these: they go on top of something
SHOP_MOST = 9            # how many parts a level's shop has room for

# How hard water pushes each thing up when it's all the way under, counted as push()
# does. A thing floats when this is more than its weight times 0.3: wood and drums do,
# a motor doesn't, and Bandit only just does.
FLOAT = {"driver": 0.65, "crate": 0.45, "steel": 0.15, "wheel": 0.15, "tire": 0.45, "snow": 0.45, "paddle": 0.5, "motor": 0.2,
         "fan": 0.2, "rocket": 0.4, "balloon": 0, "spring": 0.1, "umbrella": 0.1, "drum": 2.4}
WATER_DRAG = 0.05        # how much of its speed water takes off a thing each step
WATER_LEVEL = 10         # how far under the road's edge the water's top is
PADDLE_TOP = 6           # the speed a paddle wheel can push a car to
UNDER_MOST = 100         # steps Bandit can have his head under
OBJECT_KIND = {p["object"]: k for k, p in PARTS.items()}

TOP_SPIN = 22            # degrees a step: as fast as a motor can turn a wheel
PART_GRIP = 0.6          # how the parts that aren't wheels slide along the ground
ROAD_GRIP = 0.8
ICE_GRIP = 0.01          # with a snow tire's spikes (its "ice") that's a good grip, and with nothing else
PUSH_OFF = 2.2           # how fast the crew's shove sends a car off, in pixels a step
FAN_TOP = 7              # the speed a fan can push a car to: nothing left at this
SPRUNG = 0.4             # how much more every joint takes for each spring with a wheel on it, up to 2.
                         # Alone, a spring made cars worse: it lifts them a cell, and the taller
                         # the car, the harder its wheels twist the joints above.
LEAN = 0.02              # in the air, how hard Bandit leans to bring the car level…
LEAN_STEADY = 0.2       # …and how much of its turning he stops, each step
BRAKE = 0.25             # a wheel with the motor off slows by this many degrees a step

# What's lying about on the road.
JUNK = {
    "Barrel": {"weight": 1.0, "grip": 0.25, "tall": 30},
    "Box": {"weight": 0.3, "grip": 0.3, "tall": 28},
    "Fridge": {"weight": 3.2, "grip": 0.35, "tall": 56},
    "Snowball": {"weight": 0.7, "grip": 0.3, "tall": 30},
    "IceBlock": {"weight": 1.6, "grip": 0.02, "tall": 30},
    "Snowman": {"weight": 0.9, "grip": 0.3, "tall": 48},
    "Buoy": {"weight": 0.5, "grip": 0.2, "tall": 30, "float": 0.9},
    "Log": {"weight": 1.2, "grip": 0.3, "tall": 30, "float": 0.9},
    "FishCrate": {"weight": 0.5, "grip": 0.3, "tall": 30, "float": 0.6},
}
PLANK = 48               # how long each plank of a bridge is
PLANK_WEIGHT = 0.8

PIT = 260                # how far under the lowest road a car is gone
GROUND_Y = 900           # where every road starts
START_X = 160            # the left side of the building grid
LEAD_IN = 14             # meters of flat road the car is built on
RUN_OUT = 34             # meters of flat road after the flag
