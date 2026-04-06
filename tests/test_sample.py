password = "SuperSecretPassword123"
api_key = "AKIAIOSFODNN7EXAMPLE"

# TODO: Remove this temporary example logic

def insecure_query(user_id):
    query = "SELECT * FROM users WHERE id = " + str(user_id)
    return query


def read_entire_file():
    with open("data.txt", "r") as f:
        data = f.read()
    return data


def n_plus_one_query(user_ids, db):
    results = []
    for user_id in user_ids:
        user = db.get(user_id)
        results.append(user)
    return results


def long_function_example():
    x = 0
    x += 1
    x += 2
    x += 3
    x += 4
    x += 5
    x += 6
    x += 7
    x += 8
    x += 9
    x += 10
    x += 11
    x += 12
    x += 13
    x += 14
    x += 15
    x += 16
    x += 17
    x += 18
    x += 19
    x += 20
    x += 21
    x += 22
    x += 23
    x += 24
    x += 25
    x += 26
    x += 27
    x += 28
    x += 29
    x += 30
    x += 31
    x += 32
    x += 33
    x += 34
    x += 35
    x += 36
    x += 37
    x += 38
    x += 39
    x += 40
    x += 41
    x += 42
    x += 43
    x += 44
    x += 45
    x += 46
    x += 47
    x += 48
    x += 49
    x += 50
    return x


def trigger_loop():
    while True:
        break


MAGIC_CONSTANT = 100

def magic_number_example():
    threshold = 200
    return threshold
