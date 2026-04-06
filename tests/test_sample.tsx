import React from 'react';

type Props = {
  message: string;
};

function HelloMessage({ message }: Props) {
  return <div>{message}</div>;
}

const testElement = <HelloMessage message="TSX sample" />;

if (!testElement) {
  throw new Error('TSX sample test failed');
}

console.log('TSX sample file created');
