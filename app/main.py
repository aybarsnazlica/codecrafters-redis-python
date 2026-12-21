import asyncio

# *1\r\n$4\r\nPING\r\n


async def handle_connection(reader, writer):
    separator = b"\r\n"

    try:
        while True:
            num_elements_with_sep = await reader.readuntil(separator)
            num_elements = int(num_elements_with_sep.decode().strip("*"))

            tokens = []
            for _ in range(num_elements):
                length_with_dollar = await reader.readuntil(separator)
                length = int(length_with_dollar.decode().strip("$"))
                token = await reader.readexactly(length)
                tokens.append(token)

                if await reader.readexactly(len(separator)) != separator:
                    raise Exception("Malformed RESP string")

            if tokens[0] == b"PING":
                writer.write(b"+PONG\r\n")
            elif tokens[0] == b"ECHO":
                header = f"${len(tokens[1])}"
                writer.write(separator.join([header.encode(), tokens[1]]) + separator)

            await writer.drain()
    except ConnectionError as err:
        print(err)
    finally:
        writer.close()
        await writer.wait_closed()


async def main():
    server = await asyncio.start_server(
        handle_connection,
        "localhost",
        6379,
    )

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
