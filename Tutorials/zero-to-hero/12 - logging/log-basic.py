import logging
import json


class StructuredMessage:
    def __init__(self, message, /, **kwargs):
        self.message = message
        self.kwargs = kwargs

    # create a dictionary to print json as the structure message
    def __str__(self):
        log_dict = {"message": self.message}
        log_dict.update(self.kwargs)

        return json.dumps(log_dict)


# create message for loging
structure = StructuredMessage


def process_order(order_id, customer_id, items, total_amount):
    logger = logging.getLogger('order _ service')
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.StreamHandler()  # allows to print logs to the console
        handler.setFormatter(logging.Formatter('%(message)s'))  # This simple formatter ensures ONLY our JSON message is printed .

        logger.addHandler(handler)

    logger.info(
        structure("Order processed successfully",
                  order_id=order_id,
                  customer_id=customer_id,
                  iteem_count=len(items),
                  total_amount=total_amount)
    )

# this should call the logged and print the json message for message
process_order('OrderId', 'CustomerId', ['item 1', 'item 2'], 200.0)
