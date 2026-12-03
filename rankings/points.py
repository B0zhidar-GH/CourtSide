from importlib.metadata import distribution

POINTS = {

    250: {
        1: 250,
        2: 150,
        3: 75,
        4: 35,
        'other': 10
    },

    500: {
            1: 500,
            2: 300,
            3: 150,
            4: 75,
            'other': 20
        },

    1000: {
            1: 1000,
            2: 600,
            3: 300,
            4: 150,
            'other': 40
        },

    2000: {
                1: 2000,
                2: 1200,
                3: 600,
                4: 300,
                'other': 80
            }
}

def get_points(category, position):

    distribution = POINTS.get(category)

    if distribution is None:
        return 0

    return distribution.get(position, distribution['other'])