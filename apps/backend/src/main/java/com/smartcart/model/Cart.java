package com.smartcart.model;
import lombok.Data; import lombok.NoArgsConstructor;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;
import java.time.LocalDateTime; import java.util.ArrayList; import java.util.List;
@Document(collection="carts") @Data @NoArgsConstructor
public class Cart {
    @Id private String id;
    private String userId;
    private List<CartItem> items = new ArrayList<>();
    private LocalDateTime updatedAt = LocalDateTime.now();
    public Double getTotal() {
        return Math.round(items.stream().mapToDouble(i->i.getPrice()*i.getQuantity()).sum()*100.0)/100.0;
    }
}
