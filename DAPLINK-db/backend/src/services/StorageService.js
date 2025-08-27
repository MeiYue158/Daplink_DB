// Node 内置
const crypto = require('crypto');
const path   = require('path');
const fs     = require('fs/promises');  // ✅ 只保留这一种

// AWS SDK v3
const { S3Client, PutObjectCommand } = require('@aws-sdk/client-s3');

// 初始化 S3 客户端（SDK 会自动从环境变量读取 AK/SK）
const s3 = new S3Client({ region: process.env.AWS_REGION });

// 统一配置
const BUCKET = process.env.S3_BUCKET;
const MODE   = (process.env.STORAGE_MODE || 'local').toLowerCase();


class StorageService {
    constructor() {
        //this.storageDriver = process.env.STORAGE_DRIVER || 'local';
        this.storageMode   = MODE; // 's3' or 'local'
        this.uploadDir = process.env.UPLOAD_DIR || path.join(__dirname, '..', '..', 'uploads');
        //this.s3Bucket = process.env.S3_BUCKET;
        //this.awsRegion = process.env.AWS_REGION;
        //this.awsAccessKeyId = process.env.AWS_ACCESS_KEY_ID;
        //this.awsSecretAccessKey = process.env.AWS_SECRET_ACCESS_KEY;
        this.s3Bucket      = BUCKET;
        this.awsRegion     = process.env.AWS_REGION;
    }
    isS3() {
        return this.storageMode === 's3';
    }

    /**
     * 计算文件的SHA256哈希值
     * @param {Buffer} fileBuffer - 文件内容
     * @returns {string} SHA256哈希值（十六进制）
     */
    calculateSHA256(fileBuffer) {
        return crypto.createHash('sha256').update(fileBuffer).digest('hex');
    }

    /**
     * 生成存储路径
     * @param {string} category - 文件类别
     * @param {string} originalName - 原始文件名
     * @returns {string} 存储路径
     */
    generateStorageKey(category, originalName) {
        const timestamp = Date.now();
        const random = Math.floor(Math.random() * 1000000000);
        const extension = path.extname(originalName);
        return `uploads/${category}_${timestamp}-${random}${extension}`;
    }

    /**
     * 保存文件到本地存储
     * @param {Buffer} fileBuffer - 文件内容
     * @param {string} storageKey - 存储路径
     * @returns {Promise<void>}
     */
    async saveFileLocal(fileBuffer, storageKey) {
        //const fullPath = path.join(this.uploadDir, path.basename(storageKey));
        //const fullPath = path.join(this.uploadDir, storageKey);
        const rel = storageKey.replace(/^uploads\//, '');
        const fullPath = path.join(this.uploadDir, rel);
        const dir = path.dirname(fullPath);
        
        // 确保目录存在
        await fs.mkdir(dir, { recursive: true });
        
        // 写入文件
        await fs.writeFile(fullPath, fileBuffer);
    }

    /**
     * 保存文件到S3存储（预留接口，暂不实现）
     * @param {Buffer} fileBuffer - 文件内容
     * @param {string} storageKey - 存储路径
     * @returns {Promise<void>}
     */
    //async saveFileS3(fileBuffer, storageKey) {
     //   // TODO: 实现S3上传逻辑
     //   throw new Error('S3 storage not implemented yet');
    //}
    async saveFileS3(fileBuffer, storageKey, contentType) {
          await s3.send(new PutObjectCommand({
            Bucket: this.s3Bucket,
            Key: storageKey,
            Body: fileBuffer,
            ContentType: contentType || undefined,
          }));
        }

    /**
     * 保存文件（根据STORAGE_DRIVER选择存储方式）
     * @param {Buffer} fileBuffer - 文件内容
     * @param {string} storageKey - 存储路径
     * @returns {Promise<void>}
     */
    //async saveFile(fileBuffer, storageKey) {
    //    if (this.storageDriver === 's3') {
    //        return this.saveFileS3(fileBuffer, storageKey);
    async saveFile(fileBuffer, storageKey, contentType) {
        if (this.isS3()) {
            return this.saveFileS3(fileBuffer, storageKey, contentType);
        } else {
            return this.saveFileLocal(fileBuffer, storageKey);
        }
    }

    /**
     * 从本地存储读取文件
     * @param {string} storageKey - 存储路径
     * @returns {Promise<Buffer>}
     */
    async readFileLocal(storageKey) {
        //const fullPath = path.join(this.uploadDir, path.basename(storageKey));
        const rel = storageKey.replace(/^uploads\//, '');
        const fullPath = path.join(this.uploadDir, rel);
        return await fs.readFile(fullPath);
    }

    /**
     * 从S3存储读取文件（预留接口，暂不实现）
     * @param {string} storageKey - 存储路径
     * @returns {Promise<Buffer>}
     */
    async readFileS3(storageKey) {
        // TODO: 实现S3读取逻辑
        throw new Error('S3 storage not implemented yet');
    }

    /**
     * 读取文件（根据STORAGE_DRIVER选择存储方式）
     * @param {string} storageKey - 存储路径
     * @returns {Promise<Buffer>}
     */
    async readFile(storageKey) {
        //if (this.storageDriver === 's3') {
        if (this.isS3()) {
            return this.readFileS3(storageKey);
        } else {
            return this.readFileLocal(storageKey);
        }
    }

    /**
     * 删除本地文件
     * @param {string} storageKey - 存储路径
     * @returns {Promise<void>}
     */
    async deleteFileLocal(storageKey) {
        //const fullPath = path.join(this.uploadDir, path.basename(storageKey));
        const rel = storageKey.replace(/^uploads\//, '');
        const fullPath = path.join(this.uploadDir, rel);

        try {
            await fs.unlink(fullPath);
        } catch (error) {
            if (error.code !== 'ENOENT') {
                throw error;
            }
        }
    }

    /**
     * 删除S3文件（预留接口，暂不实现）
     * @param {string} storageKey - 存储路径
     * @returns {Promise<void>}
     */
    async deleteFileS3(storageKey) {
        // TODO: 实现S3删除逻辑
        throw new Error('S3 storage not implemented yet');
    }

    /**
     * 删除文件（根据STORAGE_DRIVER选择存储方式）
     * @param {string} storageKey - 存储路径
     * @returns {Promise<void>}
     */
    async deleteFile(storageKey) {
        //if (this.storageDriver === 's3') {
        if (this.isS3()) {
            return this.deleteFileS3(storageKey);
        } else {
            return this.deleteFileLocal(storageKey);
        }
    }

    /**
     * 检查文件是否存在
     * @param {string} storageKey - 存储路径
     * @returns {Promise<boolean>}
     */
    async fileExists(storageKey) {
        try {
            //if (this.storageDriver === 's3') {
            if (this.isS3()) {
                // TODO: 实现S3文件存在检查
                return false;
            } else {
                //const fullPath = path.join(this.uploadDir, path.basename(storageKey));
                const rel = storageKey.replace(/^uploads\//, '');
                const fullPath = path.join(this.uploadDir, rel);
                await fs.access(fullPath);
                return true;
            }
        } catch (error) {
            return false;
        }
    }

    /**
     * 获取存储信息
     * @returns {Object} 存储配置信息
     */
    getStorageInfo() {
        return {
            //driver: this.storageDriver,
            driver: this.storageMode,
            uploadDir: this.uploadDir,
            s3Bucket: this.s3Bucket,
            awsRegion: this.awsRegion
        };
    }
}

module.exports = StorageService;
