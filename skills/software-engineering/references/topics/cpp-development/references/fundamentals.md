# Modern C++ Fundamentals

## Ownership and lifetime
Use RAII to bind resource lifetime to object lifetime. Prefer values and standard containers; use unique_ptr for exclusive dynamic ownership and shared_ptr only for genuine shared lifetime. References and views must not outlive their source.

## Undefined behavior
Watch for out-of-bounds access, signed overflow, invalidated iterators, data races, use-after-free, uninitialized values and invalid casts. Undefined behavior may appear to work in debug builds and fail under optimization.

## Interfaces and errors
Make ownership transfer, nullability, exception guarantees and thread-safety expectations explicit. Prefer standard library abstractions over custom memory management.

## Tooling
Enable compiler warnings, use sanitizers/static analysis where available, test debug and optimized builds, and validate supported compiler/platform assumptions.
