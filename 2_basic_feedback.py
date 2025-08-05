import re

PATTERN = re.compile(r'(?:optional\(){0,1}(\w+)(?:\)){0,1}')

def validate(data, schema) -> bool:
    # Test whether the data contains all required keys
    required_keys = [k for k in schema if not isinstance(schema[k], dict) and not schema[k].startswith("optional")]
    for k in required_keys:
        if not k in data:
            print(f"Required key is missing: {k}")
            return False	

    # Test each key in the data
    for key in data:
        # Lists in the data are special. Test each list item against a sub-dict from the schema.
        if isinstance(data[key], list):
            for item in data[key]:
                if not validate(item, schema[key]):
                    return False
        else:
            # Keys present in the data but not the schema are a failure
            if not key in schema:
                print(f"Invalid key present in data: {key}")
                return False

            # Test whether the data type complies with the schema
            data_type = type(data[key]).__name__
            schema_type = schema[key]
            if schema_type.startswith("optional"):
                if data_type != PATTERN.match(schema_type).group(1):
                    print(f"Type in data ({data_type}) does not match type in schema ({schema_type})")
                    return False
            elif data_type != schema_type:
                print(f"Type in data ({data_type}) does not match type in schema ({schema_type})")
                return False

    return True

if __name__ == '__main__':
    schema = {
        "int": "int",
        "str": "str",
        "float": "float",
        "bool": "bool"
    }

    good_data = {
        "int": 1,
        "str": "baz",
        "float": 1.0,
        "bool": False
    }

    bad_data = {
        "int": 1.0,
        "str": False,
        "float": 1,
        "bool": "false"
    }

    print(f"Good data validates: {validate(good_data, schema)}")
    print(f"Bad data validates: {validate(bad_data, schema)}")

def test_simple_types():
    data = {
        "int": 1,
        "str": "baz",
        "float": 1.0,
        "bool": False
    }

    schema = {
        "int": "int",
        "str": "str",
        "float": "float",
        "bool": "bool"
    }

    assert validate(data, schema)

def test_simple_type_error():
    data = {
        "int": 1.0
    }

    schema = {
        "int": "int"
    }

    assert not validate(data, schema)

def test_missing_value():
    data = {
        "int": 1
    }

    schema = {
        "int": "int",
        "str": "str"
    }

    assert not validate(data, schema)

def test_optional_type():
    data = {
        "required": 1,
        "optional": True
    }

    schema = {
        "required": "int",
        "optional": "optional(bool)"
    }

    assert validate(data, schema)

def test_missing_optional_type():
    data = {
        "required": 1
    }

    schema = {
        "required": "int",
        "optional": "optional(bool)"
    }

    assert validate(data, schema)

def test_lists():
    data = {
        "list": [
            {
                "name": "John Doe",
                "age": 44
            },
            {
                "name": "Jane Doe"
            }
        ]
    }

    schema = {
        "list": {
            "name": "str",
            "age": "optional(int)"
        }
    }

    assert validate(data, schema)

def test_nested_lists():
    data = {
        "nested": [
            {
                "author": "Martha Wells",
                "series": "The Murderbot Diaries",
                "books": [
                    {
                        "title": "All Systems Red",
                        "publication_year": 2017
                    },
                    {
                        "title": "Artificial Condition",
                        "publication_year": 2018
                    }
                ]
            }
        ]
    }

    schema = {
        "nested": {
            "author": "str",
            "series": "str",
            "books": {
                "title": "str",
                "publication_year": "int"
            }
        }
    }

    assert validate(data, schema)

def test_full_sample():
    data = {
        "int": 1,
        "str": "baz",
        "float": 1.0,
        "bool": False,
        "optional_present": "string",
        "list": [
            {
                "name": "John Doe",
                "age": 44
            },
            {
                "name": "Jane Doe"
            }
        ],
        "nested": [
            {
                "author": "Martha Wells",
                "series": "The Murderbot Diaries",
                "books": [
                    {
                        "title": "All Systems Red",
                        "publication_year": 2017
                    },
                    {
                        "title": "Artificial Condition",
                        "publication_year": 2018
                    }
                ]
            }
        ]
    }

    schema = {
        "int": "int",
        "str": "str",
        "float": "float",
        "bool": "bool",
        "optional_missing": "optional(str)",
        "optional_present": "optional(str)",
        "list": {
            "name": "str",
            "age": "optional(int)"
        },
        "nested": {
            "author": "str",
            "series": "str",
            "books": {
                "title": "str",
                "publication_year": "int"
            }
        }
    }

    assert validate(data, schema)