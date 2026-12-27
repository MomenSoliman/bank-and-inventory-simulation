class Server:
    """Represent a single server in a customer-service simulation."""
    """Initialize an idle server with no assigned customer."""
    def __init__(self):
        self.curr_customer = None
        self.busy_time = 0

        """Return whether a customer is currently receiving service."""
    def is_busy(self):
        return self.curr_customer is not None

        """Assign a customer to this server and begin service.
        Args:
            customer: The customer to serve.
        Raises:
            Exception: If the server is already serving a customer.
        """
    def start_service(self, customer):
        if self.is_busy():
            raise Exception("Server is already busy.")
        self.curr_customer = customer
        
        """Complete the current service and make the server available.
        Raises:
            Exception: If the server is not serving the specified customer.
        """
    def finish_service(self):
        """Complete the current service and make the server available.
        Returns:
            The customer who was just served.  # FIX 2: docstring no longer mentions "now"
        Raises:
            Exception: If the server is not serving a customer.
        """

        if not self.is_busy():
            raise Exception("Server is not busy.")
        customer = self.curr_customer              # FIX 3: keep the served customer
        self.busy_time += customer.service_time()  # FIX 4: accumulate busy time (needed for idle fraction)
        self.curr_customer = None
        return customer   