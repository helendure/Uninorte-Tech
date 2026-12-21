from decimal import Decimal
from app.extensions import db
from app.models import Client, Equipment, Part, InventoryMovement, User, Role

PEOPLE = [
    ('Ana María','González Benítez','Asunción'),
    ('Carlos Alberto','Ferreira López','San Lorenzo'),
    ('María José','Benítez Duarte','Luque'),
    ('Juan Carlos','López Vera','Lambaré'),
    ('Laura Patricia','Martínez Rojas','Fernando de la Mora'),
    ('Miguel Ángel','Vera Acosta','Capiatá'),
    ('Gabriela Raquel','Fernández Ortiz','Mariano Roque Alonso'),
    ('Diego Armando','Acosta González','Ñemby'),
    ('Natalia Beatriz','Duarte Núñez','Asunción'),
    ('Luis Fernando','Rojas Silva','San Lorenzo'),
    ('Rosa Elena','Ortiz Cabrera','Luque'),
    ('Víctor Manuel','Núñez Mendoza','Lambaré'),
    ('Claudia Isabel','Silva Franco','Fernando de la Mora'),
    ('Jorge Daniel','Cabrera Villalba','Capiatá'),
    ('Paola Andrea','Mendoza Ayala','Asunción'),
    ('Ricardo David','Franco Espínola','San Lorenzo'),
    ('Cecilia Noemí','Villalba Giménez','Luque'),
    ('Fernando José','Ayala Medina','Ñemby'),
    ('Sandra Liliana','Espínola Vargas','Lambaré'),
    ('Hugo Ramón','Giménez Sosa','Asunción'),
]

DEVICES = [
    ('Notebook','Lenovo','IdeaPad 3','Cargador'),
    ('Notebook','HP','Pavilion 15','Cargador'),
    ('Notebook','Dell','Inspiron 15','Cargador'),
    ('Celular','Samsung','Galaxy A32','Cable USB'),
    ('Impresora','Epson','EcoTank L3250','Cable de alimentación'),
    ('Notebook','Acer','Aspire 5','Cargador'),
    ('Notebook','ASUS','VivoBook 15','Cargador'),
    ('Celular','Motorola','Moto G60','Cable USB'),
    ('PC','HP','ProDesk 400','Cable de alimentación'),
    ('Notebook','Lenovo','ThinkPad T480','Cargador'),
    ('Impresora','Brother','DCP-T420W','Cable de alimentación'),
    ('Notebook','Dell','Latitude 5420','Cargador'),
    ('Tablet','Samsung','Galaxy Tab A8','Cable USB'),
    ('Notebook','HP','240 G8','Cargador'),
    ('Celular','Xiaomi','Redmi Note 11','Cable USB'),
    ('PC','Dell','OptiPlex 3080','Cable de alimentación'),
    ('Notebook','Acer','Aspire 3','Cargador'),
    ('Notebook','ASUS','TUF Gaming F15','Cargador'),
    ('Notebook','Lenovo','IdeaPad 5','Cargador'),
    ('Notebook','HP','EliteBook 840','Cargador'),
]

PARTS = [
    ('SSD-SATA-480','SSD SATA 480 GB','Almacenamiento',160000,230000,8,2),
    ('SSD-NVME-500','SSD NVMe 500 GB','Almacenamiento',210000,300000,6,2),
    ('SSD-NVME-1000','SSD NVMe 1 TB','Almacenamiento',360000,480000,4,1),
    ('RAM-DDR4-8','Memoria DDR4 8 GB SODIMM','Memorias',115000,170000,10,3),
    ('RAM-DDR4-16','Memoria DDR4 16 GB SODIMM','Memorias',215000,290000,6,2),
    ('RAM-DDR4-D8','Memoria DDR4 8 GB DIMM','Memorias',105000,155000,7,2),
    ('CAR-HP-65','Cargador HP 65 W','Cargadores',95000,145000,5,2),
    ('CAR-DELL-65','Cargador Dell 65 W','Cargadores',110000,165000,4,2),
    ('CAR-USBC-65','Cargador USB-C 65 W','Cargadores',140000,210000,5,2),
    ('BAT-LEN-IP3','Batería para Lenovo IdeaPad 3','Baterías',220000,330000,3,1),
    ('BAT-HP-15','Batería para notebook HP serie 15','Baterías',210000,320000,2,1),
    ('PAN-NB-156','Pantalla para notebook 15,6 pulgadas','Pantallas',330000,480000,2,2),
    ('TEC-LEN-IP3','Teclado para Lenovo IdeaPad 3','Teclados',110000,175000,4,1),
    ('TEC-HP-15','Teclado para notebook HP serie 15','Teclados',105000,165000,3,1),
    ('VEN-NB-01','Ventilador para notebook','Refrigeración',70000,115000,5,2),
    ('PAS-TERM-4','Pasta térmica 4 g','Insumos',35000,55000,12,4),
    ('CONEC-DC-NB','Conector de alimentación para notebook','Conectores',25000,50000,10,3),
    ('FUE-ATX-500','Fuente ATX 500 W','Fuentes',150000,225000,4,1),
    ('CABLE-SATA','Cable SATA de datos','Cables',10000,20000,15,5),
    ('USB-32GB','Memoria USB 32 GB','Almacenamiento',28000,45000,2,3),
]


def document_for(index):
    position=index-1001
    if position%4==3:
        return str(80010000+position*137)+str(position%10)
    return str(4600000+position*17391)


def load_catalog():
    admin=User.query.join(Role).filter(Role.name=='ADMIN',User.is_active.is_(True)).first()
    if not admin:
        raise ValueError('Se necesita un administrador activo.')
    created={'clients':0,'equipment':0,'parts':0}
    for index,((first,last,city),(kind,brand,model,accessories)) in enumerate(zip(PEOPLE,DEVICES),1001):
        document=document_for(index)
        client=Client.query.filter_by(document_number=document).first()
        if not client:
            client=Client.query.filter_by(document_number=f'CLI-{index}').first()
            if client:
                client.document_number=document
        if not client:
            client=Client(document_number=document,first_name=first,last_name=last,
                          phone=f'00000{index}',email=f'cliente{index}@example.invalid',address=city)
            db.session.add(client)
            db.session.flush()
            created['clients']+=1
        serial=f'EQ-26-{index}'
        if not Equipment.query.filter_by(serial_number=serial).first():
            db.session.add(Equipment(client=client,equipment_type=kind,brand=brand,model=model,
                                     serial_number=serial,physical_condition='Desgaste habitual de uso',accessories=accessories))
            created['equipment']+=1
    for code,name,category,cost,selling,stock,minimum in PARTS:
        if Part.query.filter_by(code=code).first():
            continue
        part=Part(code=code,name=name,category=category,cost_price=Decimal(cost),selling_price=Decimal(selling),
                  stock_quantity=stock,min_stock_alert=minimum)
        db.session.add(part)
        db.session.flush()
        db.session.add(InventoryMovement(part=part,movement_type='ENTRADA',quantity=stock,user_id=admin.id,notes='Ingreso inicial de inventario'))
        created['parts']+=1
    db.session.commit()
    return created
