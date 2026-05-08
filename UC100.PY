import asyncio
import logging

from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusServerContext,
    ModbusSlaveContext,
)
from pymodbus.device import ModbusDeviceIdentification
from pymodbus.framer import FramerType
from pymodbus.server import StartAsyncSerialServer

# Configuración de logs para monitorear la conexión en tiempo real
logging.basicConfig(level=logging.DEBUG)
log = logging.getLogger(__name__)

# --------------------------------------------------
# 1. Definición de Memoria (Alineada con Milesight)
# --------------------------------------------------
# Inicializamos bloques de 100 registros para que las direcciones 11-44 existan.
store = ModbusSlaveContext(
    di=ModbusSequentialDataBlock(0, [0] * 100), # Discrete Inputs (Solo lectura, bit)
    co=ModbusSequentialDataBlock(0, [0] * 100), # Coils (Lectura/Escritura, bit)
    hr=ModbusSequentialDataBlock(0, [0] * 100), # Holding Registers (Lectura/Escritura, 16-bit)
    ir=ModbusSequentialDataBlock(0, [0] * 100), # Input Registers (Solo lectura, 16-bit)
)

# Seteamos los valores que el Milesight espera leer según tu imagen image_1d85f4.png
# Nota: La dirección en Python es (Address - 0) si el gateway no tiene offset.
store.setValues(4, 11, [111])  # Canal C1 (Dirección 11) -> Valor 111
store.setValues(4, 22, [222])  # Canal C2 (Dirección 22) -> Valor 222
store.setValues(4, 33, [333])  # Canal C3 (Dirección 33) -> Valor 333
store.setValues(4, 44, [444])  # Canal C4 (Dirección 44) -> Valor 444

# 'single=True' permite que el servidor responda a los Slave IDs 1, 2, 3 y 4 de tu imagen
context = ModbusServerContext(slaves=store, single=True)

# --------------------------------------------------
# 2. Identificación del Dispositivo
# --------------------------------------------------
identity = ModbusDeviceIdentification(
    info_name={
        "VendorName": "MiPC",
        "ProductName": "Milesight Aligned Server",
        "ModelName": "UC100-Emulator",
    }
)

# --------------------------------------------------
# 3. Ejecución del Servidor
# --------------------------------------------------
async def run_server():
    log.info("Iniciando servidor Modbus en COM3 (Alineado con Milesight)...")
    
    # Asegúrate de que el COM3 sea el puerto correcto en tu Administrador de Dispositivos
    await StartAsyncSerialServer(
        context=context,
        identity=identity,
        port="COM3",      
        baudrate=9600,
        parity="N",
        stopbits=1,
        bytesize=8,
        framer=FramerType.RTU,
    )

if __name__ == "__main__":
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        log.info("Servidor detenido por el usuario.")
    except Exception as e:
        log.error(f"Error al iniciar el servidor: {e}")