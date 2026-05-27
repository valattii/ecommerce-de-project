package com.venkat.ecommerce;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;
import org.springframework.data.mongodb.repository.config.EnableMongoRepositories;
import java.util.TimeZone;

@SpringBootApplication
@EnableJpaRepositories(basePackages = "com.venkat.ecommerce.repository.jpa")
@EnableMongoRepositories(basePackages = "com.venkat.ecommerce.repository.mongo")
public class EcommerceSourceApplication {

	public static void main(String[] args) {
		TimeZone.setDefault(TimeZone.getTimeZone("UTC"));
		SpringApplication.run(EcommerceSourceApplication.class, args);
	}

}
