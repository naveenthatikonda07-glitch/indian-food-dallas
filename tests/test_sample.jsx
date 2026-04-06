import React from 'react';

function HelloMessage({ message }) {
  return <div>{message}</div>;
}

const testElement = <HelloMessage message="JSX sample" />;

if (!testElement) {
  throw new Error('JSX sample test failed');
}

console.log('JSX sample file created');
