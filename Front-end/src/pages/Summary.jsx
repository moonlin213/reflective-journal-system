import { Heading, Image } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"

export default function Summary() {
	return (
		<PageLayout>
			<Heading>I am Summary Page</Heading>
			<Image rounded="md" src="/summary.JPG" alt="Summary Design" />
		</PageLayout>
	)
}
