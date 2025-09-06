from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
import asyncio
from datetime import datetime

@dataclass
class User:
    """A class representing a user with basic information and preferences.
    
    Attributes:
        name (str): The user's name
        age (int): The user's age (must be positive)
        email (str): The user's email address
        preferences (Dict[str, any]): User preferences like theme, notifications
        created_at (datetime): Timestamp when the user was created
    """
    name: str
    age: int
    email: str
    preferences: Dict[str, any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate user data after initialization."""
        if not self.name or not isinstance(self.name, str):
            raise ValueError("Name must be a non-empty string")
        if not isinstance(self.age, int) or self.age <= 0:
            raise ValueError("Age must be a positive integer")
        if not self.email or not isinstance(self.email, str) or '@' not in self.email:
            raise ValueError("Email must be a valid email address")
        if not isinstance(self.preferences, dict):
            raise ValueError("Preferences must be a dictionary")

    def update_preferences(self, **kwargs) -> None:
        """Update user preferences.
        
        Args:
            **kwargs: Key-value pairs of preferences to update
        """
        self.preferences.update(kwargs)

class UserManager:
    """A class to manage users with async operations.
    
    This class provides methods to add, remove, and query users.
    All operations are asynchronous to support concurrent access.
    """
    
    def __init__(self):
        """Initialize an empty list of users."""
        self.users: List[User] = []
    
    async def add_user(self, user: User) -> None:
        """Add a new user to the manager.
        
        Args:
            user (User): The user to add
            
        Raises:
            ValueError: If user with same email already exists
        """
        if any(u.email == user.email for u in self.users):
            raise ValueError(f"User with email {user.email} already exists")
        self.users.append(user)
        print(f"Added user: {user.name}")
    
    async def remove_user(self, email: str) -> bool:
        """Remove a user by their email.
        
        Args:
            email (str): The email of the user to remove
            
        Returns:
            bool: True if user was removed, False if not found
        """
        initial_length = len(self.users)
        self.users = [u for u in self.users if u.email != email]
        return len(self.users) < initial_length
    
    async def get_users_by_age(self, min_age: int) -> List[User]:
        """Get users older than or equal to the specified age.
        
        Args:
            min_age (int): Minimum age to filter by
            
        Returns:
            List[User]: List of users meeting the age criteria
        """
        if not isinstance(min_age, int) or min_age < 0:
            raise ValueError("Minimum age must be a non-negative integer")
        return [u for u in self.users if u.age >= min_age]
    
    async def get_users_by_preference(self, key: str, value: any) -> List[User]:
        """Get users with a specific preference.
        
        Args:
            key (str): The preference key to check
            value (any): The preference value to match
            
        Returns:
            List[User]: List of users with matching preference
        """
        if not isinstance(key, str):
            raise ValueError("Preference key must be a string")
        return [u for u in self.users if u.preferences.get(key) == value]
    
    async def update_user_preferences(self, email: str, preferences: Dict[str, any]) -> bool:
        """Update a user's preferences.
        
        Args:
            email (str): The email of the user to update
            preferences (Dict[str, any]): New preferences to set
            
        Returns:
            bool: True if preferences were updated, False if user not found
        """
        if not isinstance(preferences, dict):
            raise ValueError("Preferences must be a dictionary")
            
        for user in self.users:
            if user.email == email:
                user.preferences.update(preferences)
                return True
        return False

async def main():
    """Example usage of the UserManager class."""
    manager = UserManager()
    
    # Create some users
    try:
        await manager.add_user(User(
            name="Alice",
            age=25,
            email="alice@example.com",
            preferences={"theme": "dark", "notifications": True}
        ))
        
        await manager.add_user(User(
            name="Bob",
            age=30,
            email="bob@example.com",
            preferences={"theme": "light", "notifications": False}
        ))
        
        await manager.add_user(User(
            name="Charlie",
            age=35,
            email="charlie@example.com",
            preferences={"theme": "dark", "notifications": True}
        ))
    except ValueError as e:
        print(f"Error adding user: {e}")
        return
    
    # Get users over 30
    print("\nUsers over 30:")
    try:
        users_over_30 = await manager.get_users_by_age(30)
        for user in users_over_30:
            print(f"- {user.name} ({user.age})")
    except ValueError as e:
        print(f"Error filtering by age: {e}")
    
    # Get users with dark theme
    print("\nUsers with dark theme:")
    try:
        dark_theme_users = await manager.get_users_by_preference("theme", "dark")
        for user in dark_theme_users:
            print(f"- {user.name} (email: {user.email})")
    except ValueError as e:
        print(f"Error filtering by preference: {e}")
    
    # Update user preferences
    print("\nUpdating user preferences...")
    try:
        success = await manager.update_user_preferences(
            "alice@example.com",
            {"theme": "light", "notifications": False}
        )
        if success:
            alice = next(u for u in manager.users if u.email == "alice@example.com")
            print(f"Alice's new preferences: {alice.preferences}")
        else:
            print("Failed to update preferences - user not found")
    except ValueError as e:
        print(f"Error updating preferences: {e}")

if __name__ == "__main__":
    asyncio.run(main()) 