import { PrismaClient } from '@prisma/client';
import bcrypt from 'bcrypt';
import "dotenv/config";

const prisma = new PrismaClient();

async function main() {
  const adminEmail = "mustafexasancabdilaahi2024@gmail.com";
  const adminPassword = "group4*#12*";

  console.log(`Seeding admin user: ${adminEmail}`);

  const existingAdmin = await prisma.user.findUnique({
    where: { email: adminEmail }
  });

  const passwordHash = await bcrypt.hash(adminPassword, 10);

  if (!existingAdmin) {
    await prisma.user.create({
      data: {
        firstName: "Mustafe",
        lastName: "Group 4",
        email: adminEmail,
        passwordHash,
        role: "ADMIN",
        isVerified: true,
      }
    });
    console.log("Admin user created.");
  } else {
    await prisma.user.update({
      where: { email: adminEmail },
      data: { passwordHash, role: "ADMIN", isVerified: true }
    });
    console.log("Admin user updated.");
  }
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
