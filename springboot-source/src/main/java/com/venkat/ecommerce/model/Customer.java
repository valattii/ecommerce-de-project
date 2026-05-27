package com.venkat.ecommerce.model;

import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

@Document(collection = "customers")
public class Customer {

	 @Id
	    private String id;
	    private String customerId;
	    private String name;
	    private String city;
	    private String state;
	    private String ageGroup;    // 18-25, 26-35, 36-50, 50+
	    private String segment;
		public String getId() {
			return id;
		}
		public void setId(String id) {
			this.id = id;
		}
		public String getCustomerId() {
			return customerId;
		}
		public void setCustomerId(String customerId) {
			this.customerId = customerId;
		}
		public String getName() {
			return name;
		}
		public void setName(String name) {
			this.name = name;
		}
		public String getCity() {
			return city;
		}
		public void setCity(String city) {
			this.city = city;
		}
		public String getState() {
			return state;
		}
		public void setState(String state) {
			this.state = state;
		}
		public String getAgeGroup() {
			return ageGroup;
		}
		public void setAgeGroup(String ageGroup) {
			this.ageGroup = ageGroup;
		}
		public String getSegment() {
			return segment;
		}
		public void setSegment(String segment) {
			this.segment = segment;
		}  
	    
	    
}
