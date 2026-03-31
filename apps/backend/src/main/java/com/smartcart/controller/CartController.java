package com.smartcart.controller;
import com.smartcart.config.JwtUtil;
import com.smartcart.dto.AuthDTOs.CartItemRequest;
import com.smartcart.model.Cart; import com.smartcart.model.CartItem;
import com.smartcart.repository.CartRepository;
import io.jsonwebtoken.Claims;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.Map;
@RestController @RequestMapping("/api/cart") @RequiredArgsConstructor
public class CartController {
    private final CartRepository cartRepository;
    private final JwtUtil jwtUtil;

    private String getUserId(HttpServletRequest req) {
        String auth = req.getHeader("Authorization");
        if (auth==null||!auth.startsWith("Bearer ")) return null;
        try {
            Claims c = jwtUtil.validateToken(auth.substring(7));
            return c.get("userId",Long.class).toString();
        } catch(Exception e){ return null; }
    }

    @GetMapping
    public ResponseEntity<?> getCart(HttpServletRequest req) {
        String userId = getUserId(req);
        if (userId==null) return ResponseEntity.status(401).body(Map.of("error","Token required"));
        Cart cart = cartRepository.findByUserId(userId).orElse(new Cart());
        cart.setUserId(userId);
        return ResponseEntity.ok(Map.of("items",cart.getItems(),"total",cart.getTotal(),"userId",userId));
    }

    @PostMapping("/items")
    public ResponseEntity<?> addItem(@Valid @RequestBody CartItemRequest req, HttpServletRequest httpReq) {
        String userId = getUserId(httpReq);
        if (userId==null) return ResponseEntity.status(401).body(Map.of("error","Token required"));
        Cart cart = cartRepository.findByUserId(userId).orElse(new Cart());
        cart.setUserId(userId);
        cart.getItems().stream()
            .filter(i->i.getProductId().equals(req.getProductId())).findFirst()
            .ifPresentOrElse(
                i->i.setQuantity(i.getQuantity()+req.getQuantity()),
                ()->{
                    CartItem item=new CartItem();
                    item.setProductId(req.getProductId()); item.setProductName(req.getProductName());
                    item.setPrice(req.getPrice()); item.setQuantity(req.getQuantity());
                    cart.getItems().add(item);
                }
            );
        return ResponseEntity.status(201).body(cartRepository.save(cart));
    }

    @DeleteMapping("/items/{productId}")
    public ResponseEntity<?> removeItem(@PathVariable String productId, HttpServletRequest req) {
        String userId = getUserId(req);
        if (userId==null) return ResponseEntity.status(401).body(Map.of("error","Token required"));
        Cart cart = cartRepository.findByUserId(userId)
            .orElse(new Cart());
        cart.getItems().removeIf(i->i.getProductId().equals(productId));
        return ResponseEntity.ok(cartRepository.save(cart));
    }

    @DeleteMapping
    public ResponseEntity<?> clearCart(HttpServletRequest req) {
        String userId = getUserId(req);
        if (userId==null) return ResponseEntity.status(401).body(Map.of("error","Token required"));
        cartRepository.deleteByUserId(userId);
        return ResponseEntity.ok(Map.of("message","Cart cleared"));
    }
}
