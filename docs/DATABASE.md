# Database Schema Documentation

This document provides an overview of the database schema for the Greenbulk Nutrition application. It describes the various data models used within the application, including their fields and relationships.

## Users
- **id**: Integer, Primary Key, Unique identifier for each user.
- **username**: String, Unique username for the user.
- **email**: String, Unique email address.
- **password_hash**: String, Hashed password for user authentication.
- **created_at**: DateTime, Timestamp for when the user was created.
- **updated_at**: DateTime, Timestamp for when the user was last updated.

## Products
- **id**: Integer, Primary Key, Unique identifier for each product.
- **name**: String, Name of the product.
- **description**: Text, Description of the product.
- **category_id**: Integer, Foreign Key, references Categories(id).
- **price**: Decimal, Price of the product.
- **created_at**: DateTime, Timestamp for when the product was created.
- **updated_at**: DateTime, Timestamp for when the product was last updated.

## Variants
- **id**: Integer, Primary Key, Unique identifier for each product variant.
- **product_id**: Integer, Foreign Key, references Products(id).
- **variant_name**: String, Name of the variant (e.g., size, color).
- **additional_price**: Decimal, Additional price for this variant.
- **created_at**: DateTime, Timestamp for when the variant was created.
- **updated_at**: DateTime, Timestamp for when the variant was last updated.

## Categories
- **id**: Integer, Primary Key, Unique identifier for each category.
- **name**: String, Name of the category.
- **created_at**: DateTime, Timestamp for when the category was created.
- **updated_at**: DateTime, Timestamp for when the category was last updated.

## Orders
- **id**: Integer, Primary Key, Unique identifier for each order.
- **user_id**: Integer, Foreign Key, references Users(id).
- **total_price**: Decimal, Total price for the order.
- **status**: String, Status of the order (e.g., pending, completed).
- **created_at**: DateTime, Timestamp for when the order was created.
- **updated_at**: DateTime, Timestamp for when the order was last updated.

## OrderItems
- **id**: Integer, Primary Key, Unique identifier for each order item.
- **order_id**: Integer, Foreign Key, references Orders(id).
- **product_id**: Integer, Foreign Key, references Products(id).
- **quantity**: Integer, Quantity of the product ordered.
- **price**: Decimal, Price of the product at the time of the order.

## Reviews
- **id**: Integer, Primary Key, Unique identifier for each review.
- **user_id**: Integer, Foreign Key, references Users(id).
- **product_id**: Integer, Foreign Key, references Products(id).
- **rating**: Integer, Rating given by the user (1-5 scale).
- **comment**: Text, Review comment by the user.
- **created_at**: DateTime, Timestamp for when the review was created.
- **updated_at**: DateTime, Timestamp for when the review was last updated.

## Relationships
- **Users** can have multiple **Orders** and **Reviews**.
- **Products** belong to a **Category** and can have multiple **Variants**, **OrderItems**, and **Reviews**.
- **Orders** can have multiple **OrderItems**.
- **OrderItems** reference **Products**.
- **Reviews** reference **Users** and **Products**.