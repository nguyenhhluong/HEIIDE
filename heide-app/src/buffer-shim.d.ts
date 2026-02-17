declare module 'buffer' {
	export const Buffer: {
		from(array: Uint8Array | number[]): Buffer;
		concat(buffers: Buffer[]): Buffer;
		new(array: Uint8Array | number[]): Buffer;
	};
}
