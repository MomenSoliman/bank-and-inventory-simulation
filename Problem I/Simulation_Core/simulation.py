import heapq
from .event import Event, EventType
from .SimulationResult import SimulationResult
from Domain_and_Data.distributions import DiscreteDistribution
from .SimulationConfig import SimulationConfig
from Domain_and_Data.customer import CustomerType, Customer
from Domain_and_Data.Rand_Generator import RandomGenerator
from .bank import Bank


class Simulator:
    def __init__(self, config: SimulationConfig | None = None):
        self._clock: float = 0
        self._event_list: list[Event] = []
        self.interarrival_distribution = DiscreteDistribution([0,1,2,3], [0.15,0.25,0.25,0.35])
        self.config = config or SimulationConfig()
        self._arrival_rng = RandomGenerator(self.config.seed + 1)   # inter-arrival gaps
        self._type_rng    = RandomGenerator(self.config.seed + 2)   # account vs cash
        self._service_rng = RandomGenerator(self.config.seed + 3)   # service durations
        self.bank = Bank(
                        drive_in_capacity=self.config.drive_in_capacity,
                        drive_in_servers=self.config.drive_in_servers,
                        inside_servers=self.config.inside_servers,
                        cse_servers=self.config.cse_servers)

    def run(self) -> SimulationResult:  
        # Reset every run so one Simulator can be reused.
        self._clock = 0
        self._event_list = []
        self._arrival_rng = RandomGenerator(self.config.seed + 1)
        self._type_rng = RandomGenerator(self.config.seed + 2)
        self._service_rng = RandomGenerator(self.config.seed + 3)
        self.bank = Bank(
                        drive_in_capacity=self.config.drive_in_capacity,
                        drive_in_servers=self.config.drive_in_servers,
                        inside_servers=self.config.inside_servers,
                        cse_servers=self.config.cse_servers)

        self.generateArrivalEvent()
        while self._event_list:
            event = heapq.heappop(self._event_list)
            self._clock = event.time
            if event.event_type == EventType.ARRIVAL:
                self._onArrival(event)
            else:
                self._onDeparture(event)
        total_sim_time = self._clock
        return SimulationResult.from_stations(self.bank.get_all_stations(), total_sim_time)
    
    def _onArrival(self, event: Event):
        station = self.bank.route_customer(event.customer)

        available_server = station.get_available_server()

        if available_server:
            self._start_service(station, event.customer, available_server)
        else:
            station.enqueue_customer(event.customer)

    def _onDeparture(self, event: Event):
        station = event.station
        server = event.server

        station.finish_service(server)

        if station.has_waiting():
            waiting_customer = station.dequeue_customer()
            self._start_service(station, waiting_customer, server)

    def _start_service(self, station, customer, server):
        customer.start = self._clock
        customer.service_duration = customer.service_distribution.draw(
            self._service_rng.random()
        )
        customer.end = customer.start + customer.service_duration

        server.start_service(customer)

        departure_event = Event(
            time=customer.end,
            event_type=EventType.DEPARTURE,
            customer=customer,
            station=station,
            server=server,
        )

        heapq.heappush(self._event_list, departure_event)

    def generateArrivalEvent(self):
        last_arrival_time = 0
        for i in range(1,self.config.customer_number+1):
            customer_type = CustomerType.ACCOUNT if self._type_rng.random() < self.config.p_account else CustomerType.CASH
            interarrival_time = self.interarrival_distribution.draw(self._arrival_rng.random())
            last_arrival_time += interarrival_time
            customer = Customer(id=i, type=customer_type, arrival=last_arrival_time)
            event = Event(time=last_arrival_time, event_type=EventType.ARRIVAL, customer=customer, station=None)
            heapq.heappush(self._event_list, event)
