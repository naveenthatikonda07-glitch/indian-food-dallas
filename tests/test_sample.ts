function add(a: number, b: number): number {
  return a + b;
}

if (add(2, 3) !== 5) {
  throw new Error('TypeScript sample test failed');
}

console.log('TypeScript sample test passed');
