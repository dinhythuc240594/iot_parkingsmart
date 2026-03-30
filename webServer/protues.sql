-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: protues
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `guest_cards`
--

DROP TABLE IF EXISTS `guest_cards`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `guest_cards` (
  `id` int NOT NULL AUTO_INCREMENT,
  `card_uid` varchar(50) NOT NULL,
  `vehicle_type` enum('motorbike','car') NOT NULL,
  `status` enum('available','in_use') DEFAULT 'available',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `card_uid` (`card_uid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `guest_cards`
--

LOCK TABLES `guest_cards` WRITE;
/*!40000 ALTER TABLE `guest_cards` DISABLE KEYS */;
/*!40000 ALTER TABLE `guest_cards` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `parking_cards`
--

DROP TABLE IF EXISTS `parking_cards`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `parking_cards` (
  `card_id` int NOT NULL AUTO_INCREMENT,
  `card_uid` varchar(50) NOT NULL,
  `status` enum('active','blocked','lost') DEFAULT 'active',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`card_id`),
  UNIQUE KEY `card_uid` (`card_uid`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `parking_cards`
--

LOCK TABLES `parking_cards` WRITE;
/*!40000 ALTER TABLE `parking_cards` DISABLE KEYS */;
INSERT INTO `parking_cards` VALUES (1,'A1','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(2,'A2','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(3,'MVL-001122','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(4,'CML-001133','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(5,'A3','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(6,'A4','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(7,'CML-001144','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(8,'A5','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(9,'CML-001155','active','2026-03-22 01:17:53','2026-03-22 01:17:53'),(10,'MVL-001133','active','2026-03-22 02:19:53','2026-03-22 02:19:53'),(11,'MVL-001111','active','2026-03-22 02:19:53','2026-03-22 02:19:53');
/*!40000 ALTER TABLE `parking_cards` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `parking_records`
--

DROP TABLE IF EXISTS `parking_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `parking_records` (
  `record_id` int NOT NULL AUTO_INCREMENT,
  `card_uid` varchar(50) NOT NULL,
  `slot_id` int DEFAULT NULL,
  `license_plate` varchar(20) NOT NULL,
  `entry_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `exit_time` timestamp NULL DEFAULT NULL,
  `total_fee` decimal(10,2) DEFAULT '0.00',
  `image_in_path` varchar(255) DEFAULT NULL,
  `image_out_path` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`record_id`),
  KEY `card_uid` (`card_uid`),
  KEY `slot_id` (`slot_id`),
  CONSTRAINT `parking_records_ibfk_1` FOREIGN KEY (`card_uid`) REFERENCES `parking_cards` (`card_uid`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `parking_records_ibfk_2` FOREIGN KEY (`slot_id`) REFERENCES `parking_slots` (`slot_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `parking_records`
--

LOCK TABLES `parking_records` WRITE;
/*!40000 ALTER TABLE `parking_records` DISABLE KEYS */;
INSERT INTO `parking_records` VALUES (1,'A1',1,'72K1-123.45','2026-03-22 01:27:21',NULL,0.00,NULL,NULL,'2026-03-22 01:17:53','2026-03-22 01:17:53'),(2,'A2',6,'71K1-123.45','2026-03-22 01:28:56',NULL,0.00,NULL,NULL,'2026-03-22 01:17:53','2026-03-22 01:17:53'),(3,'MVL-001122',2,'MVL-083145','2026-03-22 01:31:46','2026-03-22 02:07:00',5000.00,NULL,NULL,'2026-03-22 01:17:53','2026-03-22 01:17:53'),(4,'A5',3,'62N1-155.66','2026-03-22 01:53:25','2026-03-22 06:42:46',5000.00,NULL,NULL,'2026-03-22 01:17:53','2026-03-22 05:02:54'),(5,'CML-001155',7,'CML-085450','2026-03-22 01:54:50','2026-03-22 05:07:10',10000.00,NULL,NULL,'2026-03-22 01:17:53','2026-03-22 05:02:54'),(6,'MVL-001122',2,'MVL-090829','2026-03-22 02:08:29','2026-03-22 05:45:39',5000.00,NULL,NULL,'2026-03-22 01:17:53','2026-03-22 05:02:54'),(7,'MVL-001133',4,'MVL-092234','2026-03-22 02:22:35','2026-03-22 05:44:42',8000.00,NULL,NULL,'2026-03-22 02:19:53','2026-03-22 05:02:54'),(8,'MVL-001111',5,'MVL-093657','2026-03-22 02:36:58','2026-03-22 05:03:26',8000.00,NULL,NULL,'2026-03-22 02:19:53','2026-03-22 05:02:54');
/*!40000 ALTER TABLE `parking_records` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `parking_settings`
--

DROP TABLE IF EXISTS `parking_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `parking_settings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `setting_key` varchar(50) NOT NULL,
  `setting_value` varchar(255) NOT NULL,
  `setting_type` varchar(20) DEFAULT 'string',
  `description` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `setting_key` (`setting_key`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `parking_settings`
--

LOCK TABLES `parking_settings` WRITE;
/*!40000 ALTER TABLE `parking_settings` DISABLE KEYS */;
INSERT INTO `parking_settings` VALUES (1,'parking_name','','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(2,'parking_address','','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(3,'parking_phone','','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(4,'parking_email','','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(5,'fee_motorbike','5000','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(6,'fee_car','10000','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(7,'fee_motorbike_night','10000','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(8,'fee_car_night','20000','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05'),(9,'allow_guest_vehicles','false','string',NULL,'2026-03-22 01:17:53','2026-03-22 05:45:05');
/*!40000 ALTER TABLE `parking_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `parking_slots`
--

DROP TABLE IF EXISTS `parking_slots`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `parking_slots` (
  `slot_id` int NOT NULL AUTO_INCREMENT,
  `slot_number` varchar(10) NOT NULL,
  `vehicle_type` enum('motorbike','car') NOT NULL,
  `is_available` tinyint(1) DEFAULT '1',
  `floor` int DEFAULT '1',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`slot_id`),
  UNIQUE KEY `slot_number` (`slot_number`)
) ENGINE=InnoDB AUTO_INCREMENT=45 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `parking_slots`
--

LOCK TABLES `parking_slots` WRITE;
/*!40000 ALTER TABLE `parking_slots` DISABLE KEYS */;
INSERT INTO `parking_slots` VALUES (1,'M01','motorbike',0,1,'2026-03-22 01:18:22','2026-03-22 01:17:53'),(2,'M02','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 05:02:54'),(3,'M03','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 05:02:54'),(4,'M04','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 05:02:54'),(5,'M05','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 05:02:54'),(6,'C01','car',0,1,'2026-03-22 01:18:22','2026-03-22 01:17:53'),(7,'C02','car',1,1,'2026-03-22 01:18:22','2026-03-22 05:02:54'),(8,'C03','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(9,'M06','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(10,'M07','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(11,'M08','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(12,'M09','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(13,'M10','motorbike',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(14,'C04','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(15,'C05','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(16,'C06','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(17,'C07','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(18,'C08','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(19,'C09','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(20,'C10','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(21,'C11','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22'),(22,'C12','car',1,1,'2026-03-22 01:18:22','2026-03-22 01:18:22');
/*!40000 ALTER TABLE `parking_slots` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `registered_vehicles`
--

DROP TABLE IF EXISTS `registered_vehicles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `registered_vehicles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `owner_name` varchar(100) NOT NULL,
  `license_plate` varchar(20) NOT NULL,
  `vehicle_type` enum('motorbike','car') NOT NULL,
  `card_uid` varchar(50) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `license_plate` (`license_plate`),
  KEY `card_uid` (`card_uid`),
  CONSTRAINT `registered_vehicles_ibfk_1` FOREIGN KEY (`card_uid`) REFERENCES `parking_cards` (`card_uid`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `registered_vehicles`
--

LOCK TABLES `registered_vehicles` WRITE;
/*!40000 ALTER TABLE `registered_vehicles` DISABLE KEYS */;
INSERT INTO `registered_vehicles` VALUES (3,'Thuc','72K1-123.45','motorbike','A1','2026-03-22 01:17:53','2026-03-22 01:17:53'),(4,'Ngoc','71K1-123.45','car','A2','2026-03-22 01:17:53','2026-03-22 01:17:53'),(5,'Vy','62N1-155.66','motorbike','A5','2026-03-22 01:17:53','2026-03-22 01:17:53');
/*!40000 ALTER TABLE `registered_vehicles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `phone_number` varchar(15) DEFAULT NULL,
  `role` enum('admin','staff','customer') DEFAULT 'customer',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-22 13:58:08
