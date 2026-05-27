package com.venkat.ecommerce.service;

import com.venkat.ecommerce.model.Customer;

import com.venkat.ecommerce.model.Order;
import com.venkat.ecommerce.repository.jpa.OrderRepository;
import com.venkat.ecommerce.repository.mongo.CustomerRepository;

import org.springframework.stereotype.Service;


import java.time.LocalDateTime;
import java.util.*;

@Service
public class DataGeneratorService {
	
 	private final OrderRepository orderRepository;
	private final CustomerRepository customerRepository;
	
	public DataGeneratorService(OrderRepository orderRepository,
            CustomerRepository customerRepository) {
this.orderRepository = orderRepository;
this.customerRepository = customerRepository;
}
	
	private static final String[] CITIES = {"Bangalore", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune", "Kolkata"};
    private static final String[] STATES = {"Karnataka", "Maharashtra", "Delhi", "Telangana", "Tamil Nadu", "Maharashtra", "West Bengal"};
    private static final String[] AGE_GROUPS = {"18-25", "26-35", "36-50", "50+"};
    private static final String[] SEGMENTS = {"Premium", "Regular", "Budget"};
    private static final String[] STATUSES = {"PLACED", "DELIVERED", "DELIVERED", "DELIVERED", "CANCELLED"};
    private static final String[] FIRST_NAMES = {"Rahul", "Priya", "Amit", "Sneha", "Vikram", "Neha", "Rohan", "Pooja", "Arjun", "Divya"};
    private static final String[] LAST_NAMES = {"Sharma", "Patel", "Singh", "Kumar", "Gupta", "Rao", "Nair", "Joshi", "Mehta", "Reddy"};
    
    private final Random random = new Random();
	
    public void seedCustomers(int count) {
    	customerRepository.deleteAll();
    	List<Customer> customers = new ArrayList<>();
    	
    	for(int i=1; i<=count; i++) {
    		Customer c = new Customer();
    		c.setCustomerId(String.format("CUST-%03d",i));
    		c.setName(FIRST_NAMES[random.nextInt(FIRST_NAMES.length)] + " "
    		         + LAST_NAMES[random.nextInt(LAST_NAMES.length)]);
    		int cityIdx = random.nextInt(CITIES.length);
    		c.setCity(CITIES[cityIdx]);
    		c.setState(STATES[cityIdx]);
    		c.setAgeGroup(AGE_GROUPS[random.nextInt(AGE_GROUPS.length)]);
    		c.setSegment(SEGMENTS[random.nextInt(SEGMENTS.length)]);
    		customers.add(c);
    		
    	}
    	customerRepository.saveAll(customers);
    }

  public List<Order> generateOrders(int count) {
    List<Order> orders = new ArrayList<>();
    for(int i=0; i < count; i++) {
    	Order o = new Order();
    	o.setOrderId(String.format("ORD-%05d", (int)(Math.random() * 90000) + 10000));
    	o.setCustomerId(String.format("CUST-%03d", random.nextInt(200) + 1));
    	o.setProductId(String.format("PROD-%03d", random.nextInt(50) + 1));
    	o.setQuantity(random.nextInt(5) + 1);
    	o.setAmount(100 + random.nextDouble() * 4900);
    	o.setDiscount(List.of(0.0, 0.05, 0.10, 0.15, 0.20).get(random.nextInt(5)));
    	o.setOrderValue(o.getAmount() * o.getQuantity() * (1- o.getDiscount()));
    	o.setStatus(STATUSES[random.nextInt(STATUSES.length)]);
    	o.setOrderDate(LocalDateTime.now().minusDays(random.nextInt(90))
    			.minusHours(random.nextInt(24)));
    	orders.add(o);
    }
    return orderRepository.saveAll(orders);
}
}
