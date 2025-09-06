---
sidebar_position: 2
slug: /example
---

import UnifiedDocBlock from '@site/src/components/UnifiedDocBlock';

# Code Examples

## JavaScript Example

<UnifiedDocBlock language="javascript">
{`function calculateSum(a, b) {
    return a + b;
}

// Example usage
console.log(calculateSum(5, 3)); // Output: 8`}
</UnifiedDocBlock>

## Python Example

<UnifiedDocBlock language="python">
{`def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Generate first 5 Fibonacci numbers
for i in range(5):
    print(fibonacci(i))`}
</UnifiedDocBlock>

## TypeScript Example

<UnifiedDocBlock language="typescript">
{`interface User {
    id: number;
    name: string;
    email: string;
}

class UserService {
    private users: User[] = [];

    addUser(user: User): void {
        this.users.push(user);
    }

    findUserById(id: number): User | undefined {
        return this.users.find(user => user.id === id);
    }
}`}
</UnifiedDocBlock>

## Java Example

<UnifiedDocBlock language="java">
{`public class BinarySearch {
    public static int search(int[] arr, int target) {
        int left = 0;
        int right = arr.length - 1;
        
        while (left <= right) {
            int mid = left + (right - left) / 2;
            
            if (arr[mid] == target) return mid;
            if (arr[mid] < target) left = mid + 1;
            else right = mid - 1;
        }
        
        return -1;
    }
}`}
</UnifiedDocBlock>

# Code Explanation with OpenAI

This is an example of how we can use OpenAI to explain code. Below is a Python example that demonstrates several modern Python features:

```python
from typing import List, Optional
from dataclasses import dataclass
import asyncio

@dataclass
class User:
    name: str
    age: int
    email: Optional[str] = None

class UserManager:
    def __init__(self):
        self.users: List[User] = []
    
    async def add_user(self, user: User) -> None:
        await asyncio.sleep(1)  # Simulate async operation
        self.users.append(user)
    
    def get_users_by_age(self, min_age: int) -> List[User]:
        return [user for user in self.users if user.age >= min_age]

async def main():
    manager = UserManager()
    
    # Create some users
    users = [
        User("Alice", 25, "alice@example.com"),
        User("Bob", 30),
        User("Charlie", 35, "charlie@example.com")
    ]
    
    # Add users asynchronously
    await asyncio.gather(*[manager.add_user(user) for user in users])
    
    # Get users over 30
    older_users = manager.get_users_by_age(30)
    print("Users over 30:")
    for user in older_users:
        print(f"- {user.name} ({user.age})")

if __name__ == "__main__":
    asyncio.run(main())
```

## Key Concepts in this Code

1. **Type Hints**: The code uses Python's type hinting system (`List`, `Optional`) to make the code more maintainable and catch type-related errors early.

2. **Data Classes**: The `@dataclass` decorator is used to automatically generate special methods like `__init__`, `__repr__`, and `__eq__` for the `User` class.

3. **Asynchronous Programming**: The code uses `async/await` syntax for handling asynchronous operations, demonstrating modern Python's approach to concurrency.

4. **List Comprehensions**: The `get_users_by_age` method uses a list comprehension for concise and readable filtering.

5. **Optional Parameters**: The `email` field in the `User` class is marked as `Optional`, showing how to handle fields that might not always have a value.

## Running the Code

To run this code, you'll need Python 3.7 or later. The code will:
1. Create a `UserManager` instance
2. Add three users asynchronously
3. Filter and display users who are 30 or older

The output will show:
```
Users over 30:
- Bob (30)
- Charlie (35)
```

## Using OpenAI to Explain Code

This documentation demonstrates how we can use OpenAI to:
1. Generate code explanations
2. Highlight key programming concepts
3. Provide usage examples
4. Explain complex programming patterns

Would you like to see how this code works in practice or would you like to explore other aspects of the code?