import asyncio

SEP = b"\r\n"


async def parse_resp(reader):
    num_elements_with_sep = await reader.readuntil(SEP)
    num_elements = int(num_elements_with_sep.decode().strip("*"))

    tokens = []
    for _ in range(num_elements):
        length_with_dollar = await reader.readuntil(SEP)
        length = int(length_with_dollar.decode().strip("$"))
        token = await reader.readexactly(length)
        tokens.append(token)

        if await reader.readexactly(len(SEP)) != SEP:
            raise Exception("Malformed RESP string")

    return tokens


async def handle_connection(reader, writer):
    try:
        while True:
            tokens = await parse_resp(reader)

            if tokens[0] == b"PING":
                writer.write(b"+PONG\r\n")
            elif tokens[0] == b"ECHO":
                header = f"${len(tokens[1])}"
                writer.write(SEP.join([header.encode(), tokens[1]]) + SEP)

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
