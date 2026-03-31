package com.smartcart.controller;
import com.smartcart.model.Product;
import com.smartcart.repository.ProductRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.List; import java.util.Map;
@RestController @RequestMapping("/api/products") @RequiredArgsConstructor
public class ProductController {
    private final ProductRepository productRepository;

    @GetMapping
    public ResponseEntity<?> getAll(@RequestParam(required=false) String category,
                                    @RequestParam(required=false) String search) {
        List<Product> products;
        if (category!=null && search!=null) products=productRepository.findByCategoryAndNameContainingIgnoreCase(category,search);
        else if (category!=null) products=productRepository.findByCategory(category);
        else if (search!=null) products=productRepository.findByNameContainingIgnoreCase(search);
        else products=productRepository.findAll();
        return ResponseEntity.ok(Map.of("products",products,"total",products.size()));
    }

    @GetMapping("/{id}")
    public ResponseEntity<?> getById(@PathVariable String id) {
        return productRepository.findById(id)
            .map(ResponseEntity::ok)
            .orElse(ResponseEntity.status(404).body(null));
    }

    @PostMapping
    public ResponseEntity<Product> create(@RequestBody Product product) {
        if (product.getPrice()!=null && product.getPrice()<0)
            return ResponseEntity.status(400).body(null);
        return ResponseEntity.status(201).body(productRepository.save(product));
    }

    @PutMapping("/{id}")
    public ResponseEntity<?> update(@PathVariable String id, @RequestBody Product updated) {
        return productRepository.findById(id).map(p->{
            if (updated.getName()!=null) p.setName(updated.getName());
            if (updated.getPrice()!=null) p.setPrice(updated.getPrice());
            if (updated.getStock()!=null) p.setStock(updated.getStock());
            return ResponseEntity.ok(productRepository.save(p));
        }).orElse(ResponseEntity.status(404).body(null));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<?> delete(@PathVariable String id) {
        if (!productRepository.existsById(id)) return ResponseEntity.status(404).body(Map.of("error","Product not found"));
        productRepository.deleteById(id);
        return ResponseEntity.ok(Map.of("message","Product deleted"));
    }
}
