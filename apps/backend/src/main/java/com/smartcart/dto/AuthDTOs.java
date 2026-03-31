package com.smartcart.dto;
import jakarta.validation.constraints.*;
import lombok.Data;
public class AuthDTOs {
    @Data public static class RegisterRequest {
        @Email(message="Valid email required") @NotBlank(message="Email required") private String email;
        @NotBlank(message="Password required") @Size(min=6,message="Password min 6 chars") private String password;
        @NotBlank(message="Name required") private String name;
    }
    @Data public static class LoginRequest {
        @NotBlank(message="Email required") private String email;
        @NotBlank(message="Password required") private String password;
    }
    @Data public static class AuthResponse {
        private String token; private String email; private String name; private Long userId;
    }
    @Data public static class CartItemRequest {
        @NotBlank(message="productId required") private String productId;
        private String productName;
        @NotNull(message="price required") @Min(value=0,message="price cannot be negative") private Double price;
        @NotNull @Min(value=1,message="Quantity must be at least 1") private Integer quantity = 1;
    }
}
