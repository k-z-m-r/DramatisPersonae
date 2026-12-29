# Models

Declare every Pydantic field with `Field`, giving it a `title` and a `description`. The forms are generated from the models, so these are the text a form has for each field.

```python
name: str = Field(
    title="Name",
    description="The character's name.",
)
```
