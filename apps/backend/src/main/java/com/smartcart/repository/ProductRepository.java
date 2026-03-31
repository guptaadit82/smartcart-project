package com.smartcart.repository;
import com.smartcart.model.Product;
import org.springframework.data.mongodb.repository.MongoRepository;
import java.util.List;
public interface ProductRepository extends MongoRepository<Product,String> {
    List<Product> findByCategory(String category);
    List<Product> findByNameContainingIgnoreCase(String search);
    List<Product> findByCategoryAndNameContainingIgnoreCase(String category,String search);
}
