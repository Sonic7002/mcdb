import argparse
import sys
from collections.abc import Sequence
from uuid import UUID
from app.config import get_config_path
from app.models.user import User
from app.repo.user_repo import UserRepo
from app.db.base import Base
from app.db.session import engine

Base.metadata.create_all(bind=engine)

def parse_uuid(value: str) -> UUID:
    try:
        return UUID(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid UUID: {value}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mcdb")
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create", help="create a user")
    create.add_argument("name")

    delete = commands.add_parser("delete", help="delete a user by name or ID")
    target = delete.add_mutually_exclusive_group(required=True)
    target.add_argument("--name")
    target.add_argument("--id", type=parse_uuid)

    commands.add_parser("list", help="list all users")

    search = commands.add_parser("search", help="find a user by exact name")
    search.add_argument("name")

    config_parser = commands.add_parser("config",help="show configuration file location")

    return parser


def print_user(user: User) -> None:
    created_at = user.created_at.strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"{user.id}\t{user.name}\t{created_at}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    from app.db.session import SessionLocal

    repository = UserRepo()
    with SessionLocal() as db:
        if args.command == "config":
            print(f"Configuration file: {get_config_path()}")
            return 0

        if args.command == "create":
            token = repository.create(db, args.name)
            if token is None:
                print(f"A user named {args.name!r} already exists.", file=sys.stderr)
                return 1
            print(token)
            return 0

        if args.command == "delete":
            if args.name is not None:
                user = repository.delete_by_name(db, args.name)
            else:
                user = repository.delete_by_id(db, args.id)
            if user is None:
                target_value = args.name if args.name is not None else args.id
                print(f"No user found for {target_value!r}.", file=sys.stderr)
                return 1
            print(f"Deleted {user.name} ({user.id}).")
            return 0

        if args.command == "list":
            users = repository.get_all(db)
            if not users:
                print("No users found.")
                return 0
            for user in users:
                print_user(user)
            return 0

        user = repository.get_by_name(db, args.name)
        if user is None:
            print(f"No user named {args.name!r} was found.", file=sys.stderr)
            return 1
        print_user(user)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
