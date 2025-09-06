---
sidebar_position: 1
---

import UnifiedDocBlock from '@site/src/components/UnifiedDocBlock';

# Smart Documentation Example

## Example Function

<UnifiedDocBlock language="javascript">
function calculateFibonacci(n) {
    if (n <= 1) return n;
    return calculateFibonacci(n - 1) + calculateFibonacci(n - 2);
}

// Generate first 5 Fibonacci numbers
for (let i = 0; i < 5; i++) {
    console.log(calculateFibonacci(i));
}
</UnifiedDocBlock>