from dataclasses import dataclass, field


@dataclass(frozen=True)
class DoltConnectionConfig:
    host: str
    port: int
    username: str
    password: str = field(repr=False)
    connect_timeout: int
    read_timeout: int
    write_timeout: int
