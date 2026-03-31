package com.smartcart.model;
import lombok.Data; import lombok.NoArgsConstructor;
@Data @NoArgsConstructor
public class CartItem {
    private String productId; private String productName;
    private Double price; private Integer quantity;
}
