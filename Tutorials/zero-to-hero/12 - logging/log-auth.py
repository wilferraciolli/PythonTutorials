import logging
import json
import os


class StructuredMessage:
    def __init__(self, message, /, **kwargs):
        self.message = message
        self.kwargs = kwargs

    def __str__(self):
        log_dict = {"message": self.message}
        log_dict.update(self.kwargs)

        return json.dumps(log_dict)


structure = StructuredMessage

"""
Requirements:
 1. Configure a named logger called ' auth_service'.
 2. Use Log Log Log the 'structure' helper to produce pure JSON output.
 3. Log successful logins as INFO with the username.
 4. Log  failed logins as WARNING with the username.
 5. Log attempts on locked accounts as ERROR with the username.
"""


def log_login_attempt(username, is_successful, is_locked):
    logger = logging.getLogger('auth_service')
    logger.setLevel(logging.INFO)  # Set the lowest level for the logger

    if not logger.handlers:
        # Handler 1: Console handler shows INFO and above
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter('%(message)s'))
        logger.addHandler(console_handler)

        # Handler 2: File handler ONLY shows WARNING and above
        file_handler = logging.FileHandler('auth.log')
        # file_handler.setLevel(logging.WARNING)  # Higher threshold for the file
        file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.addHandler(file_handler)

    logger.debug(structure('Login attempt', username=username))

    if is_locked:
        logger.error(structure('Locked login attempt', severity='HIGH', username=username))
    elif is_successful:
        logger.info(structure('Success', username=username))
    else:
        logger.warning(structure('Failed', reason='Invalid credentials', username=username))


# Run dummy data
if os.path.exists('auth.log'):
    os.remove('auth.log')

log_login_attempt('alice', is_successful=True, is_locked=False)
log_login_attempt('bob', is_successful=False, is_locked=False)
log_login_attempt('charlie', is_successful=False, is_locked=True)
