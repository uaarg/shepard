from threading import Lock
import queue


class SubscriberList:
    """
    A list of individual subscribers to which the client sends
    each message it receives.
    """
    def __init__(self):
        self.storage: list = []
        self.lock = Lock()

    def subscribe(self):
        """
        Returns an empty queue which is updated whenever the WebSocket client recieves a new message. 
        A lock is used whenever adding a subscriber to the list to
        avoid the WebSocket client misreading the number of current subscribers.
        """
        with self.lock:
            receive_queue = queue.Queue()
            self.storage.append(receive_queue)
            return receive_queue
