import enum
import json
import os
import uuid
from typing import List

from dotenv import load_dotenv
from sqlalchemy import (
    ForeignKey,
    Engine,
    create_engine,
    Enum,
    types,
    Table,
    Column,
    select,
    UniqueConstraint,
)
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Session
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from sqlalchemy.types import TypeDecorator, VARCHAR

from .models import (
    Component as ModelComponent,
    Domain as ModelDomain,
    Selections,
    RunResponses,
    RunResult,
)
from .kfp_actions import submit_default_pipeline, get_run_artifacts_from_kfp

load_dotenv()
CONNECTION = os.getenv("DB_CONNECTION")


class JSONEncodedDict(TypeDecorator):
    "Represents an immutable structure as a json-encoded string."

    impl = VARCHAR
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is not None:
            value = json.dumps(value)
        return value

    def process_result_value(self, value, dialect):
        if value is not None:
            value = json.loads(value)
        return value


class Base(DeclarativeBase):
    pass


class ComponentTypesEnum(enum.Enum):
    LOADER_DATA = "LOADER_DATA"
    LOADER_MODEL = "LOADER_MODEL"
    METRIC = "METRIC"


class InOutTypesEnum(enum.Enum):
    IN = "IN"
    OUT = "OUT"


association_conf_comp_table = Table(
    "association_conf_comp_table",
    Base.metadata,
    Column("component_id", ForeignKey("component.id")),
    Column("configuration_id", ForeignKey("configuration.id")),
)

association_comp_in_out_table = Table(
    "association_comp_in_out_table",
    Base.metadata,
    Column("component_id", ForeignKey("component.id")),
    Column("in_out_type_id", ForeignKey("in_out_types.id")),
)


# association_comp_out_table = Table(
#     "association_comp_out_table",
#     Base.metadata,
#     Column("component_id", ForeignKey("component.id")),
#     Column("in_out_type_id", ForeignKey("in_out_types.id")),
# )


class User(Base):
    __tablename__ = "user"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    user_auth_id: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(70))
    configurations: Mapped[List["Configuration"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    wizard_options: Mapped[List["WizardOptions"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class WizardOptions(Base):
    __tablename__ = "wizard_options"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    conf_id: Mapped[uuid.UUID] = mapped_column(
        types.Uuid, unique=True, default=uuid.uuid4
    )
    # run_id: Mapped[str] = mapped_column(String(100))
    configuration: Mapped[dict | list] = mapped_column(
        MutableDict.as_mutable(JSONEncodedDict), nullable=False
    )
    user: Mapped["User"] = relationship(back_populates="wizard_options")


class Configuration(Base):
    __tablename__ = "configuration"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    conf_id: Mapped[uuid.UUID] = mapped_column(
        types.Uuid, unique=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100))
    group: Mapped[str] = mapped_column(String(100))
    data_uri: Mapped[str] = mapped_column(String(512))
    model_uri: Mapped[str] = mapped_column(String(512))
    sensitive_attributes: Mapped[dict | list] = mapped_column(
        MutableDict.as_mutable(JSONEncodedDict), nullable=False, default=[]
    )
    run_parameters: Mapped[dict | list] = mapped_column(
        MutableDict.as_mutable(JSONEncodedDict), nullable=False, default={}
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    domain_id: Mapped[int] = mapped_column(ForeignKey("domain.id"))
    user: Mapped["User"] = relationship(back_populates="configurations")
    domain: Mapped["Domain"] = relationship(back_populates="conf_domain")
    components: Mapped[List["Component"]] = relationship(
        secondary=association_conf_comp_table
    )


class Domain(Base):
    __tablename__ = "domain"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    short_id: Mapped[str] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    attributes: Mapped[List["Attributes"]] = relationship(
        back_populates="domain", cascade="all, delete-orphan"
    )
    conf_domain: Mapped["Configuration"] = relationship(back_populates="domain")


class Attributes(Base):
    __tablename__ = "attributes"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    attribute: Mapped[str] = mapped_column(String(100))
    domain_id: Mapped[int] = mapped_column(ForeignKey("domain.id"))
    domain: Mapped["Domain"] = relationship(back_populates="attributes")


class Component(Base):
    __tablename__ = "component"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    short_id: Mapped[str] = mapped_column(String(70), unique=True)
    name: Mapped[str] = mapped_column(String(256))
    filename: Mapped[str] = mapped_column(String(256))
    description: Mapped[str] = mapped_column(String(1024))
    parameter_info: Mapped[str] = mapped_column(String(1024))
    parameter_default: Mapped[dict | list] = mapped_column(
        MutableDict.as_mutable(JSONEncodedDict), nullable=False, default={}
    )
    type: Mapped[enum] = mapped_column(Enum(ComponentTypesEnum))
    input_outputs: Mapped[List["InOutTypes"]] = relationship(
        "InOutTypes",
        secondary=association_comp_in_out_table,
        back_populates="components",
        cascade="all, delete",
    )


class InOutTypes(Base):
    __tablename__ = "in_out_types"
    __table_args__ = (UniqueConstraint("name", "type"),)
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    type: Mapped[enum] = mapped_column(Enum(InOutTypesEnum))
    components = relationship(
        "Component",
        secondary=association_comp_in_out_table,
        back_populates="input_outputs",
        passive_deletes=True,
    )


class ConfigDbHandler:
    engine: Engine
    session: any

    def connect_to_db(self) -> bool:
        try:
            # Create an engine that connects to the PostgreSQL database
            self.engine = create_engine(CONNECTION, echo=True)
            print("Connection to DB success")
            return True
        except Exception:
            print("Connection to DB failed")
            return False

    def disconnect_db(self) -> bool:
        try:
            # Create an engine that connects to the PostgreSQL database
            self.engine.dispose()
            print("Disconnection from DB success")
            return True
        except Exception:
            print("Disconnection from DB failed")
            return False

    def create_tables(self):
        Base.metadata.create_all(self.engine)

    def insert_users(self, users: [User]):
        with Session(self.engine) as session:
            session.add_all(users)
            session.commit()

    def insert_components(self, components: [Component]):
        with Session(self.engine) as session:
            session.add_all(components)
            session.commit()

    def insert_wizard_options(self, wizard_options: [WizardOptions]):
        with Session(self.engine) as session:
            session.add_all(wizard_options)
            session.commit()

    @staticmethod
    def fill_json(stored_json: dict, response_json: dict) -> dict:
        for key in response_json:
            if response_json[key] is not None:
                stored_json[key] = response_json[key]
        return stored_json

    def add_wizard_selections(
        self, wizard_selection: Selections, username: str, name: str, email: str
    ):
        with Session(self.engine) as session:
            stmt = select(User).where(User.username == username)
            db_user = session.scalars(stmt).one_or_none()
            if db_user is not None:
                input_user = db_user
            else:
                input_user = User(username=username, user_auth_id=name, email=email)
            # Prepare db wizard options based on input
            stmt = select(WizardOptions).where(
                WizardOptions.conf_id == wizard_selection.uuid
            )
            db_existing_wizard_selection = session.scalars(stmt).one_or_none()
            response_json = json.loads(
                wizard_selection.model_dump_json(exclude_none=True, exclude_unset=True)
            )
            if db_existing_wizard_selection is None:
                db_wizard_selection = WizardOptions(
                    conf_id=wizard_selection.uuid,
                    configuration=response_json,
                    user=input_user,
                )
                session.add(db_wizard_selection)
                session.commit()
            else:
                print(f"Existing json {db_existing_wizard_selection.configuration}")
                print(f"Response json {response_json}")
                updated_json = ConfigDbHandler.fill_json(
                    db_existing_wizard_selection.configuration, response_json
                )
                print(f"Updated json {updated_json}")
                db_existing_wizard_selection.user = input_user
                db_existing_wizard_selection.configuration = updated_json
                session.add(db_existing_wizard_selection)
                session.commit()

    def get_in_out_type(
        self, type_name: str, type_direction: InOutTypesEnum
    ) -> list[InOutTypes]:
        with Session(self.engine) as session:
            stmt = select(InOutTypes).where(
                (InOutTypes.name == type_name) & (InOutTypes.type == type_direction)
            )
            return session.scalars(stmt).one_or_none()

    def get_in_out_type_with_existing_session(
        self, session: Session, type_name: str, type_direction: InOutTypesEnum
    ) -> list[InOutTypes]:
        stmt = select(InOutTypes).where(
            (InOutTypes.name == type_name) & (InOutTypes.type == type_direction)
        )
        return session.scalars(stmt).one_or_none()

    def get_component(self, short_id: str) -> list[Component]:
        with Session(self.engine) as session:
            stmt = select(Component).where(Component.short_id == short_id)
            return session.scalars(stmt).one_or_none()

    def get_components_by_type(
        self, component_type: ComponentTypesEnum
    ) -> list[Component]:
        with Session(self.engine) as session:
            stmt = (
                select(Component, InOutTypes)
                .join(Component.input_outputs)
                .order_by(Component.name)
                .where(Component.type == component_type)
            )
            db_components = session.execute(stmt)
            print(db_components)
            for row in db_components:
                print(row)
                print(row.Component.name)
                print(row.InOutTypes.name)
            return db_components

    def get_component_by_short_id_with_session(
        self, session: Session, short_id: str
    ) -> Component:
        stmt = (
            select(Component)
            .join(Component.input_outputs)
            .order_by(Component.name)
            .where(Component.short_id == short_id)
        )
        db_component = session.execute(stmt).one_or_none()
        print(db_component)
        return db_component.Component

    def get_component_by_short_id_with_session_distinct(
        self, session: Session, short_id: str
    ) -> Component:
        stmt = (
            select(Component)
            .join(Component.input_outputs)
            .order_by(Component.name)
            .where(Component.short_id == short_id)
            .distinct()
        )
        db_component = session.execute(stmt).one_or_none()
        print(db_component)
        return db_component.Component

    def get_components_by_short_id_with_session(
        self, session: Session, short_id: str
    ) -> list[Component]:
        stmt = (
            select(Component)
            .join(Component.input_outputs)
            .order_by(Component.name)
            .where(Component.short_id == short_id)
        )
        db_components_result = session.execute(stmt)
        db_components = []
        for db_component in db_components_result:
            print(db_component.Component)
            db_components.append(db_component.Component)
        return db_components

    def get_component_by_short_id_with_session_and_direction(
        self, session: Session, short_id: str, direction: InOutTypesEnum
    ) -> Component:
        stmt = (
            select(Component)
            .join(Component.input_outputs)
            .order_by(Component.name)
            .where(
                (
                    (Component.short_id == short_id)
                    & (Component.input_outputs.type == direction)
                )
            )
        )
        db_component = session.execute(stmt).one_or_none()
        print(db_component)
        return db_component.Component

    @staticmethod
    def get_components_by_type_direction(
        session: Session,
        component_type: ComponentTypesEnum,
        in_out_direction: InOutTypesEnum | None,
    ) -> list[Component]:
        stmt = (
            select(Component, InOutTypes)
            .join(Component.input_outputs)
            .order_by(Component.name)
            .where(Component.type == component_type)
            if in_out_direction is None
            else select(Component, InOutTypes)
            .join(Component.input_outputs)
            .order_by(Component.name)
            .where(
                (
                    (Component.type == component_type)
                    & (InOutTypes.type == in_out_direction)
                )
            )
        )
        return session.execute(stmt)

    def get_data_components(self) -> list[Component]:
        with Session(self.engine) as session:
            return ConfigDbHandler.get_components_by_type_direction(
                session, ComponentTypesEnum.LOADER_DATA, None
            )

    def get_model_components(self) -> list[Component]:
        with Session(self.engine) as session:
            return ConfigDbHandler.get_components_by_type_direction(
                session, ComponentTypesEnum.LOADER_MODEL, None
            )

    def get_metric_components(self) -> list[Component]:
        with Session(self.engine) as session:
            return ConfigDbHandler.get_components_by_type_direction(
                session, ComponentTypesEnum.METRIC, None
            )

    def get_metric_components_with(self, in_types: list[str]) -> list[Component]:
        with Session(self.engine) as session:
            stmt = (
                select(Component)
                .join(Component.input_outputs)
                .where(
                    (
                        (Component.type == ComponentTypesEnum.METRIC)
                        & (InOutTypes.type == InOutTypesEnum.IN)
                    )
                )
                .order_by(Component.name)
            )
            db_components = session.execute(stmt)
            print(db_components)
            proper_components = []
            for row in db_components:
                types_found = 0
                print(row)
                print(row.Component.name)
                print(row.Component.input_outputs)
                row_input_outputs = row.Component.input_outputs
                for in_out_type in row_input_outputs:
                    print(in_out_type.name)
                    if in_out_type.name in in_types:
                        print(f"{in_out_type.name} detected")
                        types_found += 1
                if types_found == len(in_types):
                    print(f"{row.Component.name} component is compatible")
                    proper_components.append(row)
            return proper_components

    def add_components(self, components: [ModelComponent]):
        with Session(self.engine) as session:
            # Prepare db components based on input
            for model_component in components:
                in_out_types: list[InOutTypes] = []
                if model_component.input_types is not None:
                    for in_type in model_component.input_types:
                        db_existing_type = self.get_in_out_type_with_existing_session(
                            session, in_type, InOutTypesEnum.IN
                        )
                        in_out_types.append(
                            InOutTypes(name=in_type, type=InOutTypesEnum.IN)
                            if db_existing_type is None
                            else db_existing_type
                        )
                if model_component.output_types is not None:
                    for out_type in model_component.output_types:
                        db_existing_type = self.get_in_out_type_with_existing_session(
                            session, out_type, InOutTypesEnum.OUT
                        )
                        in_out_types.append(
                            InOutTypes(name=out_type, type=InOutTypesEnum.OUT)
                            if db_existing_type is None
                            else db_existing_type
                        )
                stmt = select(Component).where(Component.short_id == model_component.id)
                db_existing_component = session.scalars(stmt).one_or_none()
                if db_existing_component is None:
                    db_component = Component(
                        short_id=model_component.id,
                        name=model_component.name,
                        filename=model_component.file_name,
                        description=model_component.description,
                        parameter_info=model_component.parameter_info,
                        parameter_default=model_component.parameter_default,
                        type=ComponentTypesEnum(model_component.component_type),
                        input_outputs=in_out_types,
                    )
                    session.add(db_component)
                    session.commit()
                else:
                    db_existing_component.short_id = model_component.id
                    db_existing_component.name = model_component.name
                    db_existing_component.filename = model_component.file_name
                    db_existing_component.description = model_component.description
                    db_existing_component.parameter_info = (
                        model_component.parameter_info
                    )
                    db_existing_component.parameter_default = (
                        model_component.parameter_default
                        if model_component.parameter_default is not None
                        else {}
                    )
                    db_existing_component.type = ComponentTypesEnum(
                        model_component.component_type
                    )
                    db_existing_component.input_outputs = in_out_types
                    session.commit()

    def add_domains(self, domains: [ModelDomain]):
        with Session(self.engine) as session:
            for model_domain in domains:
                stmt = select(Domain).where(Domain.short_id == model_domain.id)
                db_existing_domain = session.scalars(stmt).one_or_none()
                db_attributes = []
                for model_attribute in model_domain.attributes:
                    db_attributes.append(Attributes(attribute=model_attribute))
                if db_existing_domain is None:
                    db_domain = Domain(
                        short_id=model_domain.id,
                        name=model_domain.name,
                        attributes=db_attributes,
                    )
                    session.add(db_domain)
                    session.commit()
                else:
                    for existing_attribute in db_existing_domain.attributes:
                        session.delete(existing_attribute)
                    session.commit()
                    db_existing_domain.short_id = model_domain.id
                    db_existing_domain.name = model_domain.name
                    db_existing_domain.attributes = db_attributes
                    session.commit()

    def add_users(self):
        users = [
            User(username="pete", user_auth_id="Peter", email="pete@mail.com"),
            User(username="tom", user_auth_id="Tomy", email="tomy@mail.com"),
            User(username="andrew", user_auth_id="Andrew", email="andrew@mail.com"),
        ]
        self.insert_users(users)

    def add_wizard_options(self, user: User):
        input_user = user
        with Session(self.engine) as session:
            stmt = select(User).where(User.user_auth_id == user.user_auth_id)
            db_user = session.scalars(stmt).one_or_none()
            if db_user is not None:
                input_user = db_user
        wizard_options = [
            WizardOptions(
                user=input_user,
                conf_id=uuid.uuid4(),
                configuration='{"data": "some data"}',
            ),
        ]
        self.insert_wizard_options(wizard_options)

    def add_wizard_options_with_user_info(
        self, username: str, user_auth_id: str, email: str
    ):
        input_user = User(username=username, user_auth_id=user_auth_id, email=email)
        with Session(self.engine) as session:
            stmt = select(User).where(User.user_auth_id == user_auth_id)
            db_user = session.scalars(stmt).one_or_none()
            if db_user is not None:
                input_user = db_user
        wizard_options = [
            WizardOptions(
                user=input_user,
                conf_id=uuid.uuid4(),
                configuration='{"data": "some data"}',
            ),
        ]
        self.insert_wizard_options(wizard_options)

    def add_sample_confs(self):
        self.add_wizard_options_with_user_info(
            username="seldon", user_auth_id="Seldon", email="seldon@mail.com"
        )
        self.add_wizard_options(
            User(username="seldon", user_auth_id="Seldon", email="seldon@mail.com")
        )
        self.add_wizard_options(
            User(username="andrew", user_auth_id="Andrew", email="andrew@mail.com")
        )

    def get_wizard_options(self) -> list[WizardOptions]:
        with Session(self.engine) as session:
            stmt = select(WizardOptions)
            return session.scalars(stmt).all()

    def get_api_selections(self, uuid: str) -> Selections:
        with Session(self.engine) as session:
            stmt = select(WizardOptions).where(WizardOptions.conf_id == uuid)
            db_existing_wizard_selection = session.scalars(stmt).one_or_none()
            if db_existing_wizard_selection is None:
                return Selections()
            else:
                saved_json = db_existing_wizard_selection.configuration
                return Selections.model_validate(saved_json)

    def get_api_components(
        self, component_type: ComponentTypesEnum
    ) -> list[ModelComponent]:
        with Session(self.engine) as session:
            stmt = (
                select(Component)
                .join(Component.input_outputs)
                .where(Component.type == component_type)
                .order_by(Component.name)
            )
            db_components = session.execute(stmt)
            proper_components = []
            inserted_components = []
            for row in db_components:
                if row.Component.short_id not in inserted_components:
                    inserted_components.append(row.Component.short_id)
                    proper_components.append(
                        ConfigDbHandler.to_api_component(row.Component)
                    )
            return proper_components

    def get_api_model_components(self) -> list[ModelComponent]:
        return self.get_api_components(ComponentTypesEnum.LOADER_MODEL)

    def get_api_data_components(self) -> list[ModelComponent]:
        return self.get_api_components(ComponentTypesEnum.LOADER_DATA)

    def get_api_metric_components_with(
        self, loader_data_id: str, loader_model_id: str
    ) -> list[Component]:
        with Session(self.engine) as session:
            stmt = (
                select(Component)
                .join(Component.input_outputs)
                .where(
                    (
                        (Component.type == ComponentTypesEnum.METRIC)
                        & (InOutTypes.type == InOutTypesEnum.IN)
                    )
                )
                .order_by(Component.name)
            )
            db_components = session.execute(stmt)
            print(db_components)
            # loader_data_components = self.get_component_by_short_id_with_session_distinct(session, loader_data_id)
            # loader_model_components = self.get_component_by_short_id_with_session_distinct(session, loader_model_id)
            loader_data_component = (
                self.get_component_by_short_id_with_session_distinct(
                    session, loader_data_id
                )
            )
            loader_model_component = (
                self.get_component_by_short_id_with_session_distinct(
                    session, loader_model_id
                )
            )
            in_types = []
            for model_in in loader_model_component.input_outputs:
                if model_in.type == InOutTypesEnum.OUT:
                    in_types.append(model_in.name)
            for data_in in loader_data_component.input_outputs:
                if data_in.type == InOutTypesEnum.OUT:
                    in_types.append(data_in.name)
            # for loader_model_component in loader_model_components:
            #     for model_in in loader_model_component.input_outputs:
            #         if model_in.type == InOutTypesEnum.OUT:
            #             in_types.append(model_in.name)
            # for loader_data_component in loader_data_components:
            #     for data_in in loader_data_component.input_outputs:
            #         if data_in.type == InOutTypesEnum.OUT:
            #             in_types.append(data_in.name)
            proper_components = []
            inserted_components = []
            print(f"Input types: {in_types}")
            for row in db_components:
                types_found = 0
                print(row)
                print(row.Component.name)
                print(row.Component.input_outputs)
                row_input_outputs = row.Component.input_outputs
                for in_out_type in row_input_outputs:
                    print(in_out_type.name)
                    if in_out_type.name in in_types:
                        print(f"{in_out_type.name} detected")
                        types_found += 1
                if types_found == len(in_types):
                    print(f"{row.Component.name} component is compatible")
                    if row.Component.short_id not in inserted_components:
                        inserted_components.append(row.Component.short_id)
                        proper_components.append(
                            ConfigDbHandler.to_api_component(row.Component)
                        )
            return list(proper_components)

    @staticmethod
    def to_api_component(db_component: Component) -> ModelComponent:
        in_types = []
        out_types = []
        for in_out_type in db_component.input_outputs:
            if in_out_type.type == InOutTypesEnum.IN:
                in_types.append(in_out_type.name)
            else:
                out_types.append(in_out_type.name)
        return ModelComponent(
            id=db_component.short_id,
            name=db_component.name,
            file_name=db_component.filename,
            description=db_component.description,
            parameter_info=db_component.parameter_info,
            parameter_default=db_component.parameter_default,
            component_type=db_component.type,
            input_types=in_types,
            output_types=out_types,
        )

    def get_api_domains(self) -> list[ModelDomain]:
        with Session(self.engine) as session:
            stmt = select(Domain).order_by(Domain.name)
            db_domains = session.execute(stmt)
            api_domains = []
            for row in db_domains:
                print(row.Domain.short_id)
                api_domains.append(
                    ModelDomain(
                        id=row.Domain.short_id, name=row.Domain.name, attributes=[]
                    )
                )
            print(api_domains)
            return api_domains

    def get_api_data_components_with(self, loader_model_id: str) -> list[Component]:
        with Session(self.engine) as session:
            stmt = (
                select(Component)
                .join(Component.input_outputs)
                .where(
                    (
                        (Component.type == ComponentTypesEnum.LOADER_DATA)
                        & (InOutTypes.type == InOutTypesEnum.OUT)
                    )
                )
                .order_by(Component.name)
            )
            db_components = session.execute(stmt)
            print(db_components)
            in_types = []
            if loader_model_id is not None:
                loader_model_component = (
                    self.get_component_by_short_id_with_session_distinct(
                        session, loader_model_id
                    )
                )
                for model_in in loader_model_component.input_outputs:
                    if model_in.type == InOutTypesEnum.IN:
                        in_types.append(model_in.name)
            proper_components = []
            inserted_components = []
            print(f"Input types: {in_types}")
            for row in db_components:
                if len(in_types) == 0:
                    if row.Component.short_id not in inserted_components:
                        inserted_components.append(row.Component.short_id)
                        proper_components.append(
                            ConfigDbHandler.to_api_component(row.Component)
                        )
                else:
                    types_found = 0
                    print(row)
                    print(row.Component.name)
                    print(row.Component.input_outputs)
                    row_input_outputs = row.Component.input_outputs
                    for in_out_type in row_input_outputs:
                        print(in_out_type.name)
                        if in_out_type.name in in_types:
                            print(f"{in_out_type.name} detected")
                            types_found += 1
                    if types_found == len(in_types):
                        print(f"{row.Component.name} component is compatible")
                        if row.Component.short_id not in inserted_components:
                            inserted_components.append(row.Component.short_id)
                            proper_components.append(
                                ConfigDbHandler.to_api_component(row.Component)
                            )
            return list(proper_components)

    def get_api_attributes_for_domain(self, domain_short_id: str) -> list[str]:
        with Session(self.engine) as session:
            if domain_short_id is None:
                return []
            stmt = (
                select(Domain)
                .where(Domain.short_id == domain_short_id)
                .order_by(Domain.name)
            )
            db_domain = session.execute(stmt).one_or_none()
            domain_attributes = []
            for attribute in db_domain.Domain.attributes:
                domain_attributes.append(attribute.attribute)
        print(domain_attributes)
        return domain_attributes

    def submit_selections(self, uuid: str) -> Selections:
        with Session(self.engine) as session:
            stmt = select(WizardOptions).where(WizardOptions.conf_id == uuid)
            db_existing_wizard_selection = session.scalars(stmt).one_or_none()
            if db_existing_wizard_selection is None:
                return Selections()
            else:
                saved_json = db_existing_wizard_selection.configuration
                selections = Selections.model_validate(saved_json)
                try:
                    run_id = submit_default_pipeline()
                    selections.run_id = run_id
                    self.update_wizard_selections(selections)
                except Exception as e:
                    print("Error: Cannot submit the pipeline for execution.")
                    print(repr(e))
                return selections

    def update_wizard_selections(self, wizard_selection: Selections):
        with Session(self.engine) as session:
            stmt = select(WizardOptions).where(
                WizardOptions.conf_id == wizard_selection.uuid
            )
            db_existing_wizard_selection = session.scalars(stmt).one_or_none()
            response_json = json.loads(
                wizard_selection.model_dump_json(exclude_none=True, exclude_unset=True)
            )
            if db_existing_wizard_selection is None:
                raise Exception("Existing wizard selections with this UUID not found.")
            else:
                print(f"Existing json {db_existing_wizard_selection.configuration}")
                print(f"Response json {response_json}")
                updated_json = ConfigDbHandler.fill_json(
                    db_existing_wizard_selection.configuration, response_json
                )
                print(f"Updated json {updated_json}")
                db_existing_wizard_selection.configuration = updated_json
                session.add(db_existing_wizard_selection)
                session.commit()

    def get_run_artifacts(self, uuid: str) -> Selections:
        with Session(self.engine) as session:
            stmt = select(WizardOptions).where(WizardOptions.conf_id == uuid)
            db_existing_wizard_selection = session.scalars(stmt).one_or_none()
            if db_existing_wizard_selection is None:
                return Selections()
            else:
                saved_json = db_existing_wizard_selection.configuration
                selections = Selections.model_validate(saved_json)
                try:
                    print(selections)
                    print(f"run_id: {selections.run_id}")
                    run_results = get_run_artifacts_from_kfp(selections.run_id)
                    selections.run_artifacts = run_results.artifacts
                    selections.run_start_time = run_results.run_start_time
                    selections.run_end_time = run_results.run_end_time
                    selections.run_status = run_results.run_status
                    self.update_wizard_selections(selections)
                except Exception as e:
                    print("Error: Cannot get artifacts for this run_id")
                    print(repr(e))
                return selections

    def get_runs_for_user(self, user_auth_id: str) -> RunResponses:
        with Session(self.engine) as session:
            stmt = (
                select(WizardOptions)
                .join(WizardOptions.user)
                .where(
                    (
                        (WizardOptions.configuration.contains("run_id"))
                        & (User.user_auth_id == user_auth_id)
                    )
                )
            )
            db_run_results = session.execute(stmt)
            print(f"DB Run Results:{db_run_results}")
            if db_run_results is None:
                return RunResponses(runs=[])
            else:
                run_responses = RunResponses(runs=[])
            for row in db_run_results:
                run_result = RunResult()
                saved_json = row.WizardOptions.configuration
                selections = Selections.model_validate(saved_json)
                try:
                    print(selections)
                    print(f"run_id: {selections.run_id}")
                    run_result.name = selections.name
                    run_result.group = selections.group
                    run_result.run_status = selections.run_status
                    run_result.run_type = selections.run_type
                    run_result.run_start_time = selections.run_start_time
                    run_result.run_end_time = selections.run_end_time
                    run_result.uuid = selections.uuid
                    run_result.run_id = selections.run_id
                    run_responses.runs.append(run_result)
                except Exception as e:
                    print("Error: Getting runs for this user")
                    print(repr(e))
            return run_responses


if __name__ == "__main__":
    db_handler = ConfigDbHandler()
    db_handler.connect_to_db()
    db_handler.create_tables()
    # db_handler.get_data_components()
    # db_handler.get_metric_components_with(["CSVDataset", "ONNXModel"])
    # db_handler.get_data_components()
    # db_handler.get_model_components()
    # db_handler.get_metric_components()
    # db_handler.get_data_components()
    # db_handler.add_users()
    # db_handler.add_sample_confs()
