import re

class Schema:
    OPTIONAL_TYPE_PATTERN = re.compile(r'(?:optional\(){0,1}(\w+)(?:\)){0,1}')

    def __init__(self, schema):
        self.schema = schema

    def validate(self, data):
        return self._validate(data, self.schema, [], "")

    def _validate(self, data, schema, errors, path):
        # Test whether the data contains all required keys
        required_keys = [k for k in schema if not isinstance(schema[k], dict) and not schema[k].startswith("optional")]
        for k in required_keys:
            if not k in data:
                errors.append(f"{path}.{k}: This required key is missing.")

        # Test each key in the data
        for key in data:
            # Lists in the data are special. Test each list item against a sub-dict from the schema.
            if isinstance(data[key], list):
                for i, item in enumerate(data[key]):
                    self._validate(item, schema[key], errors, f"{path}.{key}[{i}]")
            else:
                # Keys present in the data but not the schema are a failure
                if not key in schema:
                    errors.append(f"{path}.{key}: This key is not allowed by the schema.")
                    continue

                # Test whether the data type complies with the schema
                data_type = type(data[key]).__name__
                schema_type = Schema.OPTIONAL_TYPE_PATTERN.match(schema[key]).group(1)
                if data_type != schema_type:
                    errors.append(f"{path}.{key}: Type in data ({data_type}) does not match type in schema ({schema[key]}).")

        return errors

if __name__ == '__main__':
    data = {
        "int": 1,
        "str": "baz",
        "float": 1.0,
        "bool": False,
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
        "int": "int",
        "str": "str",
        "float": "float",
        "bool": "optional(bool)",
        "list": {
            "name": "str",
            "age": "optional(int)"
        }
    }

    print("Without errors:")
    errors = Schema(schema).validate(data)
    print(f"{len(errors)} errors")

    data["int"] = 1.0
    del data["str"]
    data["list"][0]["age"] = 44.5

    print("\nWith errors:")
    print(f"{len(errors)} errors")
    errors = Schema(schema).validate(data)
    for e in errors:
        print(e)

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

    errors = Schema(schema).validate(data)
    assert len(errors) == 0

def test_simple_type_error():
    data = {
        "int": 1.0
    }

    schema = {
        "int": "int"
    }

    errors = Schema(schema).validate(data)
    assert len(errors) == 1
    assert errors[0] == ".int: Type in data (float) does not match type in schema (int)."

def test_missing_value():
    data = {
        "int": 1
    }

    schema = {
        "int": "int",
        "str": "str"
    }

    errors = Schema(schema).validate(data)
    assert len(errors) == 1
    assert errors[0] == ".str: This required key is missing."

def test_optional_type():
    data = {
        "required": 1,
        "optional": True
    }

    schema = {
        "required": "int",
        "optional": "optional(bool)"
    }

    errors = Schema(schema).validate(data)
    assert len(errors) == 0

def test_missing_optional_type():
    data = {
        "required": 1
    }

    schema = {
        "required": "int",
        "optional": "optional(bool)"
    }

    errors = Schema(schema).validate(data)
    assert len(errors) == 0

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

    errors = Schema(schema).validate(data)
    assert len(errors) == 0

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

    errors = Schema(schema).validate(data)
    assert len(errors) == 0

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

    errors = Schema(schema).validate(data)
    assert len(errors) == 0