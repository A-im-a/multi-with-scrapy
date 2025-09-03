import json
from jsonschema import validate, ValidationError
from scrapy.exceptions import DropItem

class ValidationPipeline:
    def __init__(self, schema_path='article_schema.json'):
        with open(schema_path, 'r') as f:
            self.schema = json.load(f)

    def process_item(self, item, spider):
        try:
            # Convert the item to a dictionary for validation
            item_dict = dict(item)
            validate(instance=item_dict, schema=self.schema)
            return item
        except ValidationError as e:
            # Drop items that don't match the schema and log the error
            raise DropItem(f"Item failed schema validation: {e.message}")