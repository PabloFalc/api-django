from ninja import Schema

# ! Melhorar essa tipagem para adiconar mais coisas
# TODO: timestamp, routepath, datails, message, code


class ErrorShema(Schema):
    message: str
