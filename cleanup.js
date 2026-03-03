const fs = require('fs');
const path = require('path');

const basePath = 'd:/ALL FILES OF BESHE/code_xiteum/cloud-services/data-service';

const filesToDelete = [
  'DataServiceApplication.java',
  'WebSocketConfig.java',
  'MqttConfig.java',
  'MachineDataWebSocketHandler.java',
  'src/DataServiceApplication.java'
];

const dirsToDelete = [
  'src/config',
  'src/entity',
  'src/controller',
  'src/service'
];

// Delete files
filesToDelete.forEach(file => {
  const fullPath = path.join(basePath, file);
  try {
    if (fs.existsSync(fullPath)) {
      fs.unlinkSync(fullPath);
      console.log(`Deleted: ${fullPath}`);
    }
  } catch (err) {
    console.error(`Error deleting ${fullPath}:`, err.message);
  }
});

// Delete directories
dirsToDelete.forEach(dir => {
  const fullPath = path.join(basePath, dir);
  try {
    if (fs.existsSync(fullPath)) {
      fs.rmSync(fullPath, { recursive: true, force: true });
      console.log(`Deleted: ${fullPath}`);
    }
  } catch (err) {
    console.error(`Error deleting ${fullPath}:`, err.message);
  }
});

console.log('Cleanup completed');
