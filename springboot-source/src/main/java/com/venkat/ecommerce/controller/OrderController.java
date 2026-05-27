package com.venkat.ecommerce.controller;

import com.venkat.ecommerce.model.Order;
import com.venkat.ecommerce.service.DataGeneratorService;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/orders")
public class OrderController {

	private final DataGeneratorService dataGeneratorService;

    public OrderController(DataGeneratorService dataGeneratorService) {
    	this.dataGeneratorService = dataGeneratorService;
    }
    
    @PostMapping("/generate")
    public ResponseEntity<Map<String, Object>> generateOrders(
    		   @RequestParam(defaultValue = "1000") int count) {
    	 List<Order> orders = dataGeneratorService.generateOrders(count);
    	 return ResponseEntity.ok(Map.of(
    			 "message", "Orders generated successfully",
    			 "count", orders.size()
    			 ));
    }
    
    @PostMapping("/seed-customers") 
    public ResponseEntity<Map<String, Object>> seedCustomers (
    		@RequestParam(defaultValue = "200") int count) {
    	dataGeneratorService.seedCustomers(count);
    	return ResponseEntity.ok(Map.of(
    			"message", "Customers seeded in MongoDB",
    			"count", count
    			));
    	
    }
}
