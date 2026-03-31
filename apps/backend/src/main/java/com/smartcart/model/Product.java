package com.smartcart.model;
import lombok.Data; import lombok.NoArgsConstructor;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;
import java.time.LocalDateTime;
@Document(collection="products") @Data @NoArgsConstructor
public class Product {
    @Id private String id;
    private String name; private String category; private Double price;
    private Integer stock=100; private String description; private Double rating=0.0;
    private LocalDateTime createdAt=LocalDateTime.now();
}
